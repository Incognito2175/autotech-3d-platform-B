"""
Rutas de la API REST — Autotech 3D Backend.

Todos los endpoints devuelven JSON puro.
El prefijo /api agrupa todos los endpoints de la API.
"""

from flask import Blueprint, jsonify, request
from sqlalchemy import or_, text

from app.models import (
    Categoria,
    CompatibilidadPieza,
    GuiaReparacion,
    Marca,
    ModeloVehiculo,
    PasoGuia,
    Pieza,
    RelacionAcople,
    TipoMotor,
    TipoVehiculo,
    db,
)

api = Blueprint("api", __name__, url_prefix="/api")


# =============================================================================
# Health check — verificación de conexión en Postman y Frontend
# =============================================================================


@api.route("/health", methods=["GET"])
def health():
    """
    Verificación de salud de la aplicación y conectividad con MySQL.
    GET /api/health
    """
    db.session.execute(text("SELECT 1"))
    return (
        jsonify(
            {
                "status": "ok",
                "app": "Autotech 3D API",
                "version": "1.0.0",
                "database": "connected",
                "message": "Conexión establecida correctamente con la aplicación",
            }
        ),
        200,
    )


# =============================================================================
# Categorías
# =============================================================================


@api.route("/categorias", methods=["GET"])
def listar_categorias():
    """Listar todas las categorías de piezas ordenadas por nombre."""
    categorias = Categoria.query.order_by(Categoria.nombre).all()
    return jsonify([cat.to_dict() for cat in categorias]), 200


@api.route("/categorias/<int:id>", methods=["GET"])
def obtener_categoria(id):
    """Obtener una categoría por ID."""
    categoria = db.get_or_404(Categoria, id)
    return jsonify(categoria.to_dict()), 200


@api.route("/categorias", methods=["POST"])
def crear_categoria():
    """Crear una nueva categoría."""
    data = request.get_json(silent=True)
    if not data or not data.get("nombre"):
        return jsonify({"error": "El campo 'nombre' es obligatorio"}), 400

    if Categoria.query.filter_by(nombre=data["nombre"]).first():
        return jsonify({"error": "Ya existe una categoría con ese nombre"}), 409

    categoria = Categoria(
        nombre=data["nombre"],
        descripcion=data.get("descripcion"),
        icono=data.get("icono"),
    )
    db.session.add(categoria)
    db.session.commit()
    return jsonify(categoria.to_dict()), 201


@api.route("/categorias/<int:id>", methods=["PUT"])
def actualizar_categoria(id):
    """Actualizar una categoría existente."""
    categoria = db.get_or_404(Categoria, id)
    data = request.get_json(silent=True) or {}

    for campo in ["nombre", "descripcion", "icono"]:
        if campo in data:
            setattr(categoria, campo, data[campo])

    db.session.commit()
    return jsonify(categoria.to_dict()), 200


@api.route("/categorias/<int:id>", methods=["DELETE"])
def eliminar_categoria(id):
    """Eliminar una categoría."""
    categoria = db.get_or_404(Categoria, id)
    db.session.delete(categoria)
    db.session.commit()
    return jsonify({"message": "Categoría eliminada correctamente"}), 200


# =============================================================================
# Piezas
# =============================================================================


@api.route("/piezas", methods=["GET"])
def listar_piezas():
    """
    Listar todas las piezas, con filtro opcional por categoría o búsqueda (?q=).
    GET /api/piezas
    GET /api/piezas?categoria_id=1
    GET /api/piezas?q=piston
    """
    query = Pieza.query

    categoria_id = request.args.get("categoria_id", type=int)
    if categoria_id is not None:
        query = query.filter_by(categoria_id=categoria_id)

    marca_id = request.args.get("marca_id", type=int)
    tipo_vehiculo_id = request.args.get("tipo_vehiculo_id", type=int)
    tipo_motor_id = request.args.get("tipo_motor_id", type=int)
    modelo_id = request.args.get("modelo_id", type=int)
    if any(
        val is not None
        for val in (marca_id, tipo_vehiculo_id, tipo_motor_id, modelo_id)
    ):
        query = query.join(CompatibilidadPieza).join(ModeloVehiculo)
        if modelo_id is not None:
            query = query.filter(ModeloVehiculo.id == modelo_id)
        if marca_id is not None:
            query = query.filter(ModeloVehiculo.marca_id == marca_id)
        if tipo_vehiculo_id is not None:
            query = query.filter(ModeloVehiculo.tipo_vehiculo_id == tipo_vehiculo_id)
        if tipo_motor_id is not None:
            query = query.filter(ModeloVehiculo.tipo_motor_id == tipo_motor_id)
        query = query.distinct()

    termino = request.args.get("q", type=str)
    if termino:
        patron = f"%{termino.strip()}%"
        query = query.filter(
            or_(
                Pieza.nombre.ilike(patron),
                Pieza.descripcion.ilike(patron),
                Pieza.funcion.ilike(patron),
            )
        )

    piezas = query.order_by(Pieza.nombre).all()
    return jsonify([p.to_dict() for p in piezas]), 200


@api.route("/piezas/<int:id>", methods=["GET"])
def obtener_pieza(id):
    """
    Obtener detalle de una pieza con sus relaciones de acople.
    GET /api/piezas/:id
    """
    pieza = db.get_or_404(Pieza, id)
    incluir_param = request.args.get("incluir_relaciones")
    incluir = True if incluir_param is None else incluir_param.lower() == "true"
    return jsonify(pieza.to_dict(incluir_relaciones=incluir)), 200


@api.route("/piezas", methods=["POST"])
def crear_pieza():
    """Crear una nueva pieza automotriz."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON requerido"}), 400
    if not data.get("nombre"):
        return jsonify({"error": "El campo 'nombre' es obligatorio"}), 400
    if not data.get("categoria_id"):
        return jsonify({"error": "El campo 'categoria_id' es obligatorio"}), 400

    if not db.session.get(Categoria, data["categoria_id"]):
        return jsonify({"error": "La categoría especificada no existe"}), 404

    pieza = Pieza(
        nombre=data["nombre"],
        descripcion=data.get("descripcion"),
        funcion=data.get("funcion"),
        categoria_id=data["categoria_id"],
        imagen_url=data.get("imagen_url"),
        modelo_3d_url=data.get("modelo_3d_url"),
    )
    db.session.add(pieza)
    db.session.commit()
    return jsonify(pieza.to_dict()), 201


@api.route("/piezas/<int:id>", methods=["PUT"])
def actualizar_pieza(id):
    """Actualizar una pieza existente."""
    pieza = db.get_or_404(Pieza, id)
    data = request.get_json(silent=True) or {}

    for campo in ["nombre", "descripcion", "funcion", "imagen_url", "modelo_3d_url"]:
        if campo in data:
            setattr(pieza, campo, data[campo])

    if "categoria_id" in data:
        if not db.session.get(Categoria, data["categoria_id"]):
            return jsonify({"error": "La categoría especificada no existe"}), 404
        pieza.categoria_id = data["categoria_id"]

    db.session.commit()
    return jsonify(pieza.to_dict()), 200


@api.route("/piezas/<int:id>", methods=["DELETE"])
def eliminar_pieza(id):
    """Eliminar una pieza automotriz."""
    pieza = db.get_or_404(Pieza, id)
    db.session.delete(pieza)
    db.session.commit()
    return jsonify({"message": "Pieza eliminada correctamente"}), 200


# =============================================================================
# Guías de Reparación
# =============================================================================


@api.route("/guias", methods=["GET"])
def listar_guias():
    """
    Listar todas las guías de reparación, con filtros opcionales por pieza o dificultad.
    GET /api/guias
    GET /api/guias?pieza_id=2
    GET /api/guias?dificultad=medio
    """
    query = GuiaReparacion.query
    pieza_id = request.args.get("pieza_id", type=int)
    if pieza_id is not None:
        query = query.filter_by(pieza_id=pieza_id)

    dificultad = request.args.get("dificultad", type=str)
    if dificultad:
        query = query.filter_by(dificultad=dificultad.lower())

    guias = query.order_by(GuiaReparacion.created_at.desc()).all()
    return jsonify([g.to_dict() for g in guias]), 200


@api.route("/guias/<int:id>", methods=["GET"])
def obtener_guia(id):
    """Obtener una guía de reparación con todos sus pasos."""
    guia = db.get_or_404(GuiaReparacion, id)
    incluir = request.args.get("incluir_pasos", "true").lower() == "true"
    return jsonify(guia.to_dict(incluir_pasos=incluir)), 200


@api.route("/guias", methods=["POST"])
def crear_guia():
    """Crear una nueva guía de reparación (opcionalmente con pasos)."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON requerido"}), 400
    for campo_req in ["titulo", "pieza_id"]:
        if not data.get(campo_req):
            return jsonify({"error": f"El campo '{campo_req}' es obligatorio"}), 400

    if not db.session.get(Pieza, data["pieza_id"]):
        return jsonify({"error": "La pieza especificada no existe"}), 404

    dificultad = data.get("dificultad", "medio")
    if dificultad not in ["facil", "medio", "dificil"]:
        return jsonify({"error": "Dificultad debe ser: facil, medio o dificil"}), 400

    guia = GuiaReparacion(
        titulo=data["titulo"],
        descripcion=data.get("descripcion"),
        dificultad=dificultad,
        tiempo_estimado=data.get("tiempo_estimado"),
        pieza_id=data["pieza_id"],
    )
    db.session.add(guia)
    db.session.flush()

    pasos = data.get("pasos") or []
    for idx, paso_data in enumerate(pasos, start=1):
        paso = PasoGuia(
            guia_id=guia.id,
            numero_paso=paso_data.get("numero_paso", idx),
            titulo=paso_data.get("titulo", f"Paso {idx}"),
            instruccion=paso_data.get("instruccion", ""),
            imagen_url=paso_data.get("imagen_url"),
            advertencia=paso_data.get("advertencia"),
        )
        db.session.add(paso)

    db.session.commit()
    return jsonify(guia.to_dict(incluir_pasos=bool(pasos))), 201


@api.route("/guias/<int:id>", methods=["DELETE"])
def eliminar_guia(id):
    """Eliminar una guía de reparación y sus pasos."""
    guia = db.get_or_404(GuiaReparacion, id)
    PasoGuia.query.filter_by(guia_id=guia.id).delete()
    db.session.delete(guia)
    db.session.commit()
    return jsonify({"message": "Guía eliminada correctamente"}), 200


# =============================================================================
# Relaciones de Acople
# =============================================================================


@api.route("/relaciones/<int:pieza_id>", methods=["GET"])
def obtener_relaciones(pieza_id):
    """Obtener todas las relaciones de ensamblaje de una pieza."""
    db.get_or_404(Pieza, pieza_id)
    relaciones = RelacionAcople.query.filter(
        (RelacionAcople.pieza_origen_id == pieza_id)
        | (RelacionAcople.pieza_destino_id == pieza_id)
    ).all()
    return jsonify([rel.to_dict() for rel in relaciones]), 200


@api.route("/relaciones", methods=["POST"])
def crear_relacion():
    """Crear una relación de acople entre dos piezas."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON requerido"}), 400

    tipos_validos = ["conecta_con", "se_ensambla_en", "requiere"]
    if data.get("tipo_relacion") not in tipos_validos:
        return (
            jsonify({"error": f"tipo_relacion debe ser uno de: {tipos_validos}"}),
            400,
        )

    if not data.get("pieza_origen_id") or not data.get("pieza_destino_id"):
        return (
            jsonify({"error": "pieza_origen_id y pieza_destino_id son obligatorios"}),
            400,
        )

    relacion = RelacionAcople(
        pieza_origen_id=data["pieza_origen_id"],
        pieza_destino_id=data["pieza_destino_id"],
        tipo_relacion=data["tipo_relacion"],
        descripcion=data.get("descripcion"),
    )
    db.session.add(relacion)
    db.session.commit()
    return jsonify(relacion.to_dict()), 201


@api.route("/relaciones/<int:id>", methods=["DELETE"])
def eliminar_relacion(id):
    """Eliminar una relación de acople."""
    relacion = db.get_or_404(RelacionAcople, id)
    db.session.delete(relacion)
    db.session.commit()
    return jsonify({"message": "Relación eliminada correctamente"}), 200


# =============================================================================
# Marcas, Tipos de Vehículo, Tipos de Motor y Modelos de Vehículo
# =============================================================================


def _slugify(text_value):
    """Convierte un nombre en un slug ASCII simple."""
    clean = text_value.strip().lower()
    for src, dst in (
        ("á", "a"),
        ("é", "e"),
        ("í", "i"),
        ("ó", "o"),
        ("ú", "u"),
        ("ñ", "n"),
    ):
        clean = clean.replace(src, dst)
    chars = [ch if ch.isalnum() else "-" for ch in clean]
    parts = [p for p in "".join(chars).split("-") if p]
    return "-".join(parts)


@api.route("/marcas", methods=["GET"])
def listar_marcas():
    """Listar todas las marcas automotrices."""
    marcas = Marca.query.order_by(Marca.nombre).all()
    return jsonify([m.to_dict() for m in marcas]), 200


@api.route("/marcas", methods=["POST"])
def crear_marca():
    """Crear una nueva marca automotriz."""
    data = request.get_json(silent=True)
    if not data or not (data.get("nombre") or "").strip():
        return jsonify({"error": "El campo 'nombre' es obligatorio"}), 400

    nombre = data["nombre"].strip()
    if Marca.query.filter_by(nombre=nombre).first():
        return jsonify({"error": "Ya existe una marca con ese nombre"}), 409

    marca = Marca(
        nombre=nombre,
        pais_origen=data.get("pais_origen"),
        logo_url=data.get("logo_url"),
    )
    db.session.add(marca)
    db.session.commit()
    return jsonify(marca.to_dict()), 201


@api.route("/tipos-vehiculo", methods=["GET"])
def listar_tipos_vehiculo():
    """Listar todos los tipos de vehículo (coche, camioneta, bus, tráiler, etc.)."""
    tipos = TipoVehiculo.query.order_by(TipoVehiculo.nombre).all()
    return jsonify([t.to_dict() for t in tipos]), 200


@api.route("/tipos-vehiculo", methods=["POST"])
def crear_tipo_vehiculo():
    """Crear un tipo de vehículo."""
    data = request.get_json(silent=True)
    if not data or not (data.get("nombre") or "").strip():
        return jsonify({"error": "El campo 'nombre' es obligatorio"}), 400

    nombre = data["nombre"].strip()
    slug = (data.get("slug") or _slugify(nombre)).strip().lower()
    if not slug:
        return jsonify({"error": "El campo 'slug' es obligatorio"}), 400

    if TipoVehiculo.query.filter(
        (TipoVehiculo.nombre == nombre) | (TipoVehiculo.slug == slug)
    ).first():
        return (
            jsonify({"error": "Ya existe un tipo de vehículo con ese nombre o slug"}),
            409,
        )

    tipo = TipoVehiculo(
        nombre=nombre,
        slug=slug,
        descripcion=data.get("descripcion"),
        ejes_tipicos=data.get("ejes_tipicos"),
        icono=data.get("icono"),
    )
    db.session.add(tipo)
    db.session.commit()
    return jsonify(tipo.to_dict()), 201


@api.route("/tipos-motor", methods=["GET"])
def listar_tipos_motor():
    """Listar todos los tipos de motor."""
    motores = TipoMotor.query.order_by(TipoMotor.nombre).all()
    return jsonify([m.to_dict() for m in motores]), 200


@api.route("/tipos-motor", methods=["POST"])
def crear_tipo_motor():
    """Crear un nuevo tipo de motor."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON requerido"}), 400
    for field in ("nombre", "combustible"):
        if not (data.get(field) or "").strip():
            return jsonify({"error": f"El campo '{field}' es obligatorio"}), 400

    nombre = data["nombre"].strip()
    codigo = (data.get("codigo") or _slugify(nombre)).strip().lower()
    if not codigo:
        return jsonify({"error": "El campo 'codigo' es obligatorio"}), 400

    if TipoMotor.query.filter(
        (TipoMotor.nombre == nombre) | (TipoMotor.codigo == codigo)
    ).first():
        return (
            jsonify({"error": "Ya existe un tipo de motor con ese nombre o código"}),
            409,
        )

    motor = TipoMotor(
        nombre=nombre,
        codigo=codigo,
        combustible=data["combustible"].strip(),
        arquitectura=data.get("arquitectura"),
        cilindrada_tipica=data.get("cilindrada_tipica"),
        descripcion=data.get("descripcion"),
    )
    db.session.add(motor)
    db.session.commit()
    return jsonify(motor.to_dict()), 201


@api.route("/vehiculos", methods=["GET"])
def listar_vehiculos():
    """Listar modelos de vehículo con filtros por marca, tipo de vehículo, motor o texto."""
    query = ModeloVehiculo.query.join(Marca).join(TipoVehiculo).join(TipoMotor)

    marca_id = request.args.get("marca_id", type=int)
    if marca_id is not None:
        query = query.filter(ModeloVehiculo.marca_id == marca_id)

    tipo_vehiculo_id = request.args.get("tipo_vehiculo_id", type=int)
    if tipo_vehiculo_id is not None:
        query = query.filter(ModeloVehiculo.tipo_vehiculo_id == tipo_vehiculo_id)

    tipo_motor_id = request.args.get("tipo_motor_id", type=int)
    if tipo_motor_id is not None:
        query = query.filter(ModeloVehiculo.tipo_motor_id == tipo_motor_id)

    epoca = request.args.get("epoca", type=str)
    if epoca:
        epoca_clean = epoca.strip().lower()
        if epoca_clean == "clasico":
            query = query.filter(
                (ModeloVehiculo.epoca == "clasico")
                | (
                    (ModeloVehiculo.epoca.is_(None))
                    & (
                        (ModeloVehiculo.anio_fin < 2000)
                        | (
                            (ModeloVehiculo.anio_fin.is_(None))
                            & (ModeloVehiculo.anio_inicio < 2000)
                        )
                    )
                )
            )
        elif epoca_clean == "moderno":
            query = query.filter(
                (ModeloVehiculo.epoca == "moderno")
                | (
                    (ModeloVehiculo.epoca.is_(None))
                    & (
                        (ModeloVehiculo.anio_fin >= 2000)
                        | (ModeloVehiculo.anio_inicio >= 2000)
                    )
                )
            )

    termino = request.args.get("q", type=str)
    if termino:
        patron = f"%{termino.strip()}%"
        query = query.filter(
            or_(
                ModeloVehiculo.nombre.ilike(patron),
                ModeloVehiculo.descripcion.ilike(patron),
                ModeloVehiculo.cilindraje.ilike(patron),
                ModeloVehiculo.alimentacion.ilike(patron),
                Marca.nombre.ilike(patron),
                TipoVehiculo.nombre.ilike(patron),
                TipoMotor.nombre.ilike(patron),
            )
        )

    modelos = query.order_by(Marca.nombre, ModeloVehiculo.nombre).all()
    return jsonify([m.to_dict() for m in modelos]), 200


@api.route("/vehiculos/<int:id>", methods=["GET"])
def obtener_vehiculo(id):
    """Obtener un modelo de vehículo con sus piezas compatibles."""
    modelo = db.get_or_404(ModeloVehiculo, id)
    incluir = request.args.get("incluir_piezas", "true").lower() == "true"
    return jsonify(modelo.to_dict(incluir_piezas=incluir)), 200


def _validar_fk_vehiculo(data):
    """Valida existencia de marca, tipo de vehículo y tipo de motor."""
    checks = (
        ("marca_id", Marca, "La marca especificada no existe"),
        (
            "tipo_vehiculo_id",
            TipoVehiculo,
            "El tipo de vehículo especificado no existe",
        ),
        ("tipo_motor_id", TipoMotor, "El tipo de motor especificado no existe"),
    )
    for field, model_cls, err_msg in checks:
        if field in data and not db.session.get(model_cls, data[field]):
            return jsonify({"error": err_msg}), 404
    return None


@api.route("/vehiculos", methods=["POST"])
def crear_vehiculo():
    """Registrar un nuevo modelo de vehículo."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON requerido"}), 400
    for field in ("nombre", "marca_id", "tipo_vehiculo_id", "tipo_motor_id"):
        if not data.get(field):
            return jsonify({"error": f"El campo '{field}' es obligatorio"}), 400

    fk_error = _validar_fk_vehiculo(data)
    if fk_error:
        return fk_error

    nombre = data["nombre"].strip()
    existente = ModeloVehiculo.query.filter_by(
        marca_id=data["marca_id"],
        nombre=nombre,
        tipo_motor_id=data["tipo_motor_id"],
    ).first()
    if existente:
        return (
            jsonify({"error": "Ya existe ese modelo con esa marca y tipo de motor"}),
            409,
        )

    epoca = data.get("epoca")
    if not epoca:
        ref_year = data.get("anio_fin") or data.get("anio_inicio")
        if ref_year is not None and int(ref_year) < 2000:
            epoca = "clasico"
        else:
            epoca = "moderno"

    modelo = ModeloVehiculo(
        nombre=nombre,
        anio_inicio=data.get("anio_inicio"),
        anio_fin=data.get("anio_fin"),
        marca_id=data["marca_id"],
        tipo_vehiculo_id=data["tipo_vehiculo_id"],
        tipo_motor_id=data["tipo_motor_id"],
        cilindraje=data.get("cilindraje"),
        potencia_hp=data.get("potencia_hp"),
        torque_nm=data.get("torque_nm"),
        alimentacion=data.get("alimentacion"),
        epoca=epoca,
        preset_3d=data.get("preset_3d"),
        color_fabrica=data.get("color_fabrica"),
        descripcion=data.get("descripcion"),
        imagen_url=data.get("imagen_url"),
        modelo_3d_url=data.get("modelo_3d_url"),
    )
    db.session.add(modelo)
    db.session.commit()
    return jsonify(modelo.to_dict()), 201


@api.route("/vehiculos/<int:id>", methods=["PUT"])
def actualizar_vehiculo(id):
    """Actualizar un modelo de vehículo."""
    modelo = db.get_or_404(ModeloVehiculo, id)
    data = request.get_json(silent=True) or {}

    fk_error = _validar_fk_vehiculo(data)
    if fk_error:
        return fk_error

    for campo in (
        "nombre",
        "anio_inicio",
        "anio_fin",
        "marca_id",
        "tipo_vehiculo_id",
        "tipo_motor_id",
        "cilindraje",
        "potencia_hp",
        "torque_nm",
        "alimentacion",
        "epoca",
        "preset_3d",
        "color_fabrica",
        "descripcion",
        "imagen_url",
        "modelo_3d_url",
    ):
        if campo in data:
            val = data[campo]
            if campo == "nombre" and isinstance(val, str):
                val = val.strip()
            setattr(modelo, campo, val)

    db.session.commit()
    return jsonify(modelo.to_dict()), 200


@api.route("/vehiculos/<int:id>", methods=["DELETE"])
def eliminar_vehiculo(id):
    """Eliminar un modelo de vehículo."""
    modelo = db.get_or_404(ModeloVehiculo, id)
    db.session.delete(modelo)
    db.session.commit()
    return jsonify({"message": "Vehículo eliminado correctamente"}), 200


@api.route("/compatibilidades", methods=["GET"])
def listar_compatibilidades():
    """Listar compatibilidades filtradas por pieza o modelo de vehículo."""
    query = CompatibilidadPieza.query
    pieza_id = request.args.get("pieza_id", type=int)
    if pieza_id is not None:
        query = query.filter_by(pieza_id=pieza_id)

    modelo_id = request.args.get("modelo_vehiculo_id", type=int)
    if modelo_id is not None:
        query = query.filter_by(modelo_vehiculo_id=modelo_id)

    return jsonify([c.to_dict() for c in query.all()]), 200


@api.route("/compatibilidades", methods=["POST"])
def crear_compatibilidad():
    """Asociar una pieza del catálogo con un modelo de vehículo."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Body JSON requerido"}), 400
    for field in ("pieza_id", "modelo_vehiculo_id"):
        if not data.get(field):
            return jsonify({"error": f"El campo '{field}' es obligatorio"}), 400

    if not db.session.get(Pieza, data["pieza_id"]):
        return jsonify({"error": "La pieza especificada no existe"}), 404
    if not db.session.get(ModeloVehiculo, data["modelo_vehiculo_id"]):
        return jsonify({"error": "El vehículo especificado no existe"}), 404

    if CompatibilidadPieza.query.filter_by(
        pieza_id=data["pieza_id"],
        modelo_vehiculo_id=data["modelo_vehiculo_id"],
    ).first():
        return jsonify({"error": "Esa compatibilidad ya está registrada"}), 409

    comp = CompatibilidadPieza(
        pieza_id=data["pieza_id"],
        modelo_vehiculo_id=data["modelo_vehiculo_id"],
        posicion=data.get("posicion"),
        notas=data.get("notas"),
    )
    db.session.add(comp)
    db.session.commit()
    return jsonify(comp.to_dict()), 201


@api.route("/compatibilidades/<int:id>", methods=["DELETE"])
def eliminar_compatibilidad(id):
    """Eliminar una compatibilidad entre pieza y vehículo."""
    comp = db.get_or_404(CompatibilidadPieza, id)
    db.session.delete(comp)
    db.session.commit()
    return jsonify({"message": "Compatibilidad eliminada correctamente"}), 200
