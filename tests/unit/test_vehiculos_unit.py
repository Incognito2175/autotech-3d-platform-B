"""
Pruebas unitarias para el módulo de Marcas, Tipos de Vehículo,
Tipos de Motor, Modelos de Vehículo (clásicos y modernos) y Compatibilidad.
"""

from app.seed import seed_database


def test_listar_catalogos_vehiculos_y_motores(client):
    """Verifica marcas (incl. Renault/VW), tipos de vehículo y tipos de motor."""
    marcas = client.get("/api/marcas").get_json()
    tipos_vehiculo = client.get("/api/tipos-vehiculo").get_json()
    tipos_motor = client.get("/api/tipos-motor").get_json()

    assert len(marcas) == 8
    assert len(tipos_vehiculo) == 8
    assert len(tipos_motor) == 7

    nombres_marcas = {m["nombre"] for m in marcas}
    assert {"Renault", "Volkswagen", "Toyota"}.issubset(nombres_marcas)

    slugs = {t["slug"] for t in tipos_vehiculo}
    assert {"familiar", "deportivo", "camioneta", "bus", "trailer"}.issubset(slugs)

    codigos = {m["codigo"] for m in tipos_motor}
    assert {
        "carburador-l4",
        "gasolina-l4",
        "diesel-turbo",
        "diesel-heavy",
        "electrico",
    }.issubset(codigos)


def test_listar_filtrar_y_detalle_vehiculos(client):
    """Verifica filtros por tipo, época (clásico/moderno) y búsqueda en /api/vehiculos."""
    todos = client.get("/api/vehiculos").get_json()
    assert len(todos) == 11

    clasicos = client.get("/api/vehiculos?epoca=clasico").get_json()
    assert len(clasicos) == 1
    r4 = clasicos[0]
    assert r4["marca_nombre"] == "Renault"
    assert "Renault 4" in r4["nombre"]
    assert r4["cilindraje"] == "1.300 cc"
    assert r4["alimentacion"] == "Carburador Solex 32"
    assert r4["preset_3d"] == "renault4"

    modernos = client.get("/api/vehiculos?epoca=moderno").get_json()
    assert len(modernos) == 10
    assert any(
        v["marca_nombre"] == "Volkswagen" and v["preset_3d"] == "beetle"
        for v in modernos
    )

    tipos = client.get("/api/tipos-vehiculo").get_json()
    trailer = next(t for t in tipos if t["slug"] == "trailer")

    trailers = client.get(f"/api/vehiculos?tipo_vehiculo_id={trailer['id']}").get_json()
    assert len(trailers) == 2
    assert all(v["tipo_vehiculo_slug"] == "trailer" for v in trailers)

    busqueda = client.get("/api/vehiculos?q=Kenworth").get_json()
    assert len(busqueda) == 1
    assert busqueda[0]["nombre"] == "T680"

    detalle = client.get(f"/api/vehiculos/{busqueda[0]['id']}").get_json()
    assert "piezas_compatibles" in detalle
    assert len(detalle["piezas_compatibles"]) >= 2


def test_filtrar_piezas_por_vehiculo_y_motor(client):
    """Verifica filtros de compatibilidad en GET /api/piezas."""
    tipos = client.get("/api/tipos-vehiculo").get_json()
    trailer = next(t for t in tipos if t["slug"] == "trailer")

    res_trailer = client.get(f"/api/piezas?tipo_vehiculo_id={trailer['id']}")
    assert res_trailer.status_code == 200
    piezas_trailer = res_trailer.get_json()
    nombres = [p["nombre"] for p in piezas_trailer]
    assert len(nombres) == len(set(nombres))
    assert "Disco de Embrague" in nombres

    detalle = client.get(f"/api/piezas/{piezas_trailer[0]['id']}").get_json()
    assert "compatibilidades" in detalle
    assert len(detalle["compatibilidades"]) >= 1


def test_crud_vehiculos_y_compatibilidad(client):
    """Verifica creación, actualización, compatibilidad y borrado."""
    res_marca = client.post(
        "/api/marcas",
        json={"nombre": "Scania", "pais_origen": "Suecia"},
    )
    assert res_marca.status_code == 201
    marca_id = res_marca.get_json()["id"]

    res_tipo = client.post(
        "/api/tipos-vehiculo",
        json={"nombre": "Furgoneta Comercial", "ejes_tipicos": 2},
    )
    assert res_tipo.status_code == 201
    tipo_data = res_tipo.get_json()
    assert tipo_data["slug"] == "furgoneta-comercial"

    res_motor = client.post(
        "/api/tipos-motor",
        json={"nombre": "Gas Natural GNV", "combustible": "GNV"},
    )
    assert res_motor.status_code == 201
    motor_id = res_motor.get_json()["id"]

    res_veh = client.post(
        "/api/vehiculos",
        json={
            "nombre": "R450",
            "anio_inicio": 1995,
            "marca_id": marca_id,
            "tipo_vehiculo_id": tipo_data["id"],
            "tipo_motor_id": motor_id,
            "potencia_hp": 450,
            "torque_nm": 2350,
            "alimentacion": "Inyección Diésel",
            "preset_3d": "trailer",
        },
    )
    assert res_veh.status_code == 201
    veh_data = res_veh.get_json()
    veh_id = veh_data["id"]
    assert veh_data["epoca"] == "clasico"
    assert veh_data["preset_3d"] == "trailer"

    res_put = client.put(
        f"/api/vehiculos/{veh_id}",
        json={"potencia_hp": 460},
    )
    assert res_put.status_code == 200
    assert res_put.get_json()["potencia_hp"] == 460

    piezas = client.get("/api/piezas").get_json()
    res_comp = client.post(
        "/api/compatibilidades",
        json={
            "pieza_id": piezas[0]["id"],
            "modelo_vehiculo_id": veh_id,
            "posicion": "Eje motriz",
        },
    )
    assert res_comp.status_code == 201
    comp_id = res_comp.get_json()["id"]

    assert client.delete(f"/api/compatibilidades/{comp_id}").status_code == 200
    assert client.delete(f"/api/vehiculos/{veh_id}").status_code == 200


def test_seed_vehiculos_es_idempotente(test_app):
    """Ejecutar seed_database() dos veces no duplica marcas ni modelos."""
    with test_app.app_context():
        seed_database()
        client = test_app.test_client()
        assert len(client.get("/api/marcas").get_json()) == 8
        assert len(client.get("/api/vehiculos").get_json()) == 11
