"""
Modelos de base de datos para la plataforma Autotech 3D.

Define las entidades principales del dominio automotriz:
categorías, piezas, guías de reparación, pasos y relaciones de acople.
"""

from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

# Instancia global de SQLAlchemy, inicializada en la fábrica de la aplicación
db = SQLAlchemy()


class Categoria(db.Model):
    """Modelo que representa una categoría de piezas automotrices."""

    __tablename__ = "categorias"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    descripcion = db.Column(db.Text, nullable=True)
    icono = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    piezas = db.relationship("Pieza", backref="categoria", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "icono": self.icono,
            "created_at": (self.created_at.isoformat() if self.created_at else None),
        }

    def __repr__(self):
        return f"<Categoria {self.nombre}>"


class Pieza(db.Model):
    """Modelo que representa una pieza o componente automotriz."""

    __tablename__ = "piezas"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    funcion = db.Column(db.Text, nullable=True)
    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias.id"), nullable=False)
    imagen_url = db.Column(db.String(500), nullable=True)
    modelo_3d_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    guias = db.relationship("GuiaReparacion", backref="pieza", lazy="dynamic")
    relaciones_origen = db.relationship(
        "RelacionAcople",
        foreign_keys="RelacionAcople.pieza_origen_id",
        backref="pieza_origen",
        lazy="dynamic",
    )
    relaciones_destino = db.relationship(
        "RelacionAcople",
        foreign_keys="RelacionAcople.pieza_destino_id",
        backref="pieza_destino",
        lazy="dynamic",
    )
    compatibilidades = db.relationship(
        "CompatibilidadPieza",
        backref="pieza",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def to_dict(self, incluir_relaciones=False):
        datos = {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "funcion": self.funcion,
            "categoria_id": self.categoria_id,
            "categoria_nombre": (self.categoria.nombre if self.categoria else None),
            "imagen_url": self.imagen_url,
            "modelo_3d_url": self.modelo_3d_url,
            "created_at": (self.created_at.isoformat() if self.created_at else None),
        }
        if incluir_relaciones:
            datos["relaciones"] = [
                r.to_dict() for r in self.relaciones_origen.all()
            ] + [r.to_dict() for r in self.relaciones_destino.all()]
            datos["compatibilidades"] = [
                c.to_dict() for c in self.compatibilidades.all()
            ]
        return datos

    def __repr__(self):
        return f"<Pieza {self.nombre}>"


class GuiaReparacion(db.Model):
    """Modelo que representa una guía de reparación paso a paso."""

    __tablename__ = "guias_reparacion"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    dificultad = db.Column(db.String(20), nullable=False, default="medio")
    tiempo_estimado = db.Column(db.String(50), nullable=True)
    pieza_id = db.Column(db.Integer, db.ForeignKey("piezas.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    pasos = db.relationship(
        "PasoGuia",
        backref="guia",
        lazy="dynamic",
        order_by="PasoGuia.numero_paso",
    )

    def to_dict(self, incluir_pasos=False):
        datos = {
            "id": self.id,
            "titulo": self.titulo,
            "descripcion": self.descripcion,
            "dificultad": self.dificultad,
            "tiempo_estimado": self.tiempo_estimado,
            "pieza_id": self.pieza_id,
            "pieza_nombre": self.pieza.nombre if self.pieza else None,
            "created_at": (self.created_at.isoformat() if self.created_at else None),
        }
        if incluir_pasos:
            datos["pasos"] = [p.to_dict() for p in self.pasos.all()]
        return datos

    def __repr__(self):
        return f"<GuiaReparacion {self.titulo}>"


class PasoGuia(db.Model):
    """Modelo que representa un paso individual dentro de una guía."""

    __tablename__ = "pasos_guia"

    id = db.Column(db.Integer, primary_key=True)
    guia_id = db.Column(
        db.Integer, db.ForeignKey("guias_reparacion.id"), nullable=False
    )
    numero_paso = db.Column(db.Integer, nullable=False)
    titulo = db.Column(db.String(200), nullable=False)
    instruccion = db.Column(db.Text, nullable=False)
    imagen_url = db.Column(db.String(500), nullable=True)
    advertencia = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "guia_id": self.guia_id,
            "numero_paso": self.numero_paso,
            "titulo": self.titulo,
            "instruccion": self.instruccion,
            "imagen_url": self.imagen_url,
            "advertencia": self.advertencia,
        }

    def __repr__(self):
        return f"<PasoGuia {self.guia_id}:Paso {self.numero_paso}>"


class RelacionAcople(db.Model):
    """Modelo que define relaciones de ensamblaje entre piezas."""

    __tablename__ = "relaciones_acople"

    id = db.Column(db.Integer, primary_key=True)
    pieza_origen_id = db.Column(db.Integer, db.ForeignKey("piezas.id"), nullable=False)
    pieza_destino_id = db.Column(db.Integer, db.ForeignKey("piezas.id"), nullable=False)
    tipo_relacion = db.Column(db.String(30), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            "id": self.id,
            "pieza_origen_id": self.pieza_origen_id,
            "pieza_origen_nombre": (
                self.pieza_origen.nombre if self.pieza_origen else None
            ),
            "pieza_destino_id": self.pieza_destino_id,
            "pieza_destino_nombre": (
                self.pieza_destino.nombre if self.pieza_destino else None
            ),
            "tipo_relacion": self.tipo_relacion,
            "descripcion": self.descripcion,
        }

    def __repr__(self):
        return f"<RelacionAcople {self.pieza_origen_id} -> {self.pieza_destino_id}>"


class Marca(db.Model):
    """Modelo que representa una marca o fabricante automotriz."""

    __tablename__ = "marcas"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    pais_origen = db.Column(db.String(80), nullable=True)
    logo_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    modelos = db.relationship("ModeloVehiculo", backref="marca", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "pais_origen": self.pais_origen,
            "logo_url": self.logo_url,
            "modelos_count": self.modelos.count(),
            "created_at": (self.created_at.isoformat() if self.created_at else None),
        }

    def __repr__(self):
        return f"<Marca {self.nombre}>"


class TipoVehiculo(db.Model):
    """Modelo que clasifica vehículos (coche, camioneta, bus, tráiler, etc.)."""

    __tablename__ = "tipos_vehiculo"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(80), nullable=False, unique=True)
    slug = db.Column(db.String(80), nullable=False, unique=True)
    descripcion = db.Column(db.Text, nullable=True)
    ejes_tipicos = db.Column(db.Integer, nullable=True)
    icono = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    modelos = db.relationship("ModeloVehiculo", backref="tipo_vehiculo", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "slug": self.slug,
            "descripcion": self.descripcion,
            "ejes_tipicos": self.ejes_tipicos,
            "icono": self.icono,
            "modelos_count": self.modelos.count(),
            "created_at": (self.created_at.isoformat() if self.created_at else None),
        }

    def __repr__(self):
        return f"<TipoVehiculo {self.nombre}>"


class TipoMotor(db.Model):
    """Modelo que define arquitecturas y combustibles de motor."""

    __tablename__ = "tipos_motor"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False, unique=True)
    codigo = db.Column(db.String(50), nullable=False, unique=True)
    combustible = db.Column(db.String(50), nullable=False)
    arquitectura = db.Column(db.String(80), nullable=True)
    cilindrada_tipica = db.Column(db.String(50), nullable=True)
    descripcion = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    modelos = db.relationship("ModeloVehiculo", backref="tipo_motor", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "codigo": self.codigo,
            "combustible": self.combustible,
            "arquitectura": self.arquitectura,
            "cilindrada_tipica": self.cilindrada_tipica,
            "descripcion": self.descripcion,
            "modelos_count": self.modelos.count(),
            "created_at": (self.created_at.isoformat() if self.created_at else None),
        }

    def __repr__(self):
        return f"<TipoMotor {self.nombre}>"


class ModeloVehiculo(db.Model):
    """Modelo específico de vehículo vinculado a marca, tipo y motorización."""

    __tablename__ = "modelos_vehiculo"
    __table_args__ = (
        db.UniqueConstraint(
            "marca_id",
            "nombre",
            "tipo_motor_id",
            name="uq_modelo_marca_nombre_motor",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    anio_inicio = db.Column(db.Integer, nullable=True)
    anio_fin = db.Column(db.Integer, nullable=True)
    marca_id = db.Column(db.Integer, db.ForeignKey("marcas.id"), nullable=False)
    tipo_vehiculo_id = db.Column(
        db.Integer, db.ForeignKey("tipos_vehiculo.id"), nullable=False
    )
    tipo_motor_id = db.Column(
        db.Integer, db.ForeignKey("tipos_motor.id"), nullable=False
    )
    cilindraje = db.Column(db.String(50), nullable=True)
    potencia_hp = db.Column(db.Integer, nullable=True)
    torque_nm = db.Column(db.Integer, nullable=True)
    alimentacion = db.Column(db.String(80), nullable=True)
    epoca = db.Column(db.String(30), nullable=True)
    preset_3d = db.Column(db.String(60), nullable=True)
    color_fabrica = db.Column(db.String(30), nullable=True)
    descripcion = db.Column(db.Text, nullable=True)
    imagen_url = db.Column(db.String(500), nullable=True)
    modelo_3d_url = db.Column(db.String(500), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    compatibilidades = db.relationship(
        "CompatibilidadPieza",
        backref="modelo_vehiculo",
        lazy="dynamic",
        cascade="all, delete-orphan",
    )

    def _inferir_epoca(self):
        if self.epoca:
            return self.epoca
        ref_year = self.anio_fin or self.anio_inicio
        if ref_year is not None and ref_year < 2000:
            return "clasico"
        return "moderno"

    def to_dict(self, incluir_piezas=False):
        datos = {
            "id": self.id,
            "nombre": self.nombre,
            "anio_inicio": self.anio_inicio,
            "anio_fin": self.anio_fin,
            "marca_id": self.marca_id,
            "marca_nombre": self.marca.nombre if self.marca else None,
            "tipo_vehiculo_id": self.tipo_vehiculo_id,
            "tipo_vehiculo_nombre": (
                self.tipo_vehiculo.nombre if self.tipo_vehiculo else None
            ),
            "tipo_vehiculo_slug": (
                self.tipo_vehiculo.slug if self.tipo_vehiculo else None
            ),
            "tipo_motor_id": self.tipo_motor_id,
            "tipo_motor_nombre": (self.tipo_motor.nombre if self.tipo_motor else None),
            "tipo_motor_codigo": (self.tipo_motor.codigo if self.tipo_motor else None),
            "combustible": (self.tipo_motor.combustible if self.tipo_motor else None),
            "cilindraje": self.cilindraje,
            "potencia_hp": self.potencia_hp,
            "torque_nm": self.torque_nm,
            "alimentacion": self.alimentacion,
            "epoca": self._inferir_epoca(),
            "preset_3d": self.preset_3d,
            "color_fabrica": self.color_fabrica,
            "descripcion": self.descripcion,
            "imagen_url": self.imagen_url,
            "modelo_3d_url": self.modelo_3d_url,
            "created_at": (self.created_at.isoformat() if self.created_at else None),
        }
        if incluir_piezas:
            datos["piezas_compatibles"] = [
                c.to_dict() for c in self.compatibilidades.all()
            ]
        return datos

    def __repr__(self):
        return f"<ModeloVehiculo {self.nombre}>"


class CompatibilidadPieza(db.Model):
    """Asociación entre piezas del catálogo y modelos de vehículo."""

    __tablename__ = "compatibilidad_piezas"
    __table_args__ = (
        db.UniqueConstraint(
            "pieza_id",
            "modelo_vehiculo_id",
            name="uq_compatibilidad_pieza_modelo",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    pieza_id = db.Column(db.Integer, db.ForeignKey("piezas.id"), nullable=False)
    modelo_vehiculo_id = db.Column(
        db.Integer, db.ForeignKey("modelos_vehiculo.id"), nullable=False
    )
    posicion = db.Column(db.String(100), nullable=True)
    notas = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        modelo = self.modelo_vehiculo
        return {
            "id": self.id,
            "pieza_id": self.pieza_id,
            "pieza_nombre": self.pieza.nombre if self.pieza else None,
            "modelo_vehiculo_id": self.modelo_vehiculo_id,
            "modelo_nombre": modelo.nombre if modelo else None,
            "marca_nombre": (modelo.marca.nombre if modelo and modelo.marca else None),
            "tipo_vehiculo_nombre": (
                modelo.tipo_vehiculo.nombre if modelo and modelo.tipo_vehiculo else None
            ),
            "tipo_motor_nombre": (
                modelo.tipo_motor.nombre if modelo and modelo.tipo_motor else None
            ),
            "tipo_motor_codigo": (
                modelo.tipo_motor.codigo if modelo and modelo.tipo_motor else None
            ),
            "posicion": self.posicion,
            "notas": self.notas,
        }

    def __repr__(self):
        return f"<CompatibilidadPieza {self.pieza_id} <-> {self.modelo_vehiculo_id}>"
