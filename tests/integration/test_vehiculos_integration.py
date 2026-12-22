"""
Pruebas de integración en MySQL para el módulo de vehículos, motores y compatibilidades.
"""

import uuid

from sqlalchemy import inspect

from app.models import Marca, TipoMotor, TipoVehiculo, db
from wsgi import app


def test_tablas_y_columnas_vehiculos_existen_en_mysql():
    """Verifica que las migraciones crearon tablas y columnas de época/preset en MySQL."""
    with app.app_context():
        inspector = inspect(db.engine)
        tablas = set(inspector.get_table_names())
        esperadas = {
            "marcas",
            "tipos_vehiculo",
            "tipos_motor",
            "modelos_vehiculo",
            "compatibilidad_piezas",
        }
        assert esperadas.issubset(tablas)

        cols_modelo = {c["name"] for c in inspector.get_columns("modelos_vehiculo")}
        assert {"alimentacion", "epoca", "preset_3d", "color_fabrica"}.issubset(
            cols_modelo
        )


def test_flujo_completo_vehiculos_mysql():
    """Valida creación, filtro por época y limpieza contra MySQL real."""
    suffix = uuid.uuid4().hex[:8]
    client = app.test_client()

    cat_id = None
    pieza_id = None
    marca_id = None
    tipo_id = None
    motor_id = None
    veh_id = None
    comp_id = None

    try:
        res_cat = client.post(
            "/api/categorias",
            json={"nombre": f"CatInt-{suffix}"},
        )
        assert res_cat.status_code == 201
        cat_id = res_cat.get_json()["id"]

        res_pieza = client.post(
            "/api/piezas",
            json={"nombre": f"PiezaInt-{suffix}", "categoria_id": cat_id},
        )
        assert res_pieza.status_code == 201
        pieza_id = res_pieza.get_json()["id"]

        res_marca = client.post(
            "/api/marcas",
            json={"nombre": f"MarcaInt-{suffix}", "pais_origen": "Francia"},
        )
        assert res_marca.status_code == 201
        marca_id = res_marca.get_json()["id"]

        res_tipo = client.post(
            "/api/tipos-vehiculo",
            json={"nombre": f"ClasicoInt-{suffix}", "ejes_tipicos": 2},
        )
        assert res_tipo.status_code == 201
        tipo_id = res_tipo.get_json()["id"]

        res_motor = client.post(
            "/api/tipos-motor",
            json={"nombre": f"CarbInt-{suffix}", "combustible": "Gasolina"},
        )
        assert res_motor.status_code == 201
        motor_id = res_motor.get_json()["id"]

        res_veh = client.post(
            "/api/vehiculos",
            json={
                "nombre": f"ModeloInt-{suffix}",
                "anio_inicio": 1982,
                "marca_id": marca_id,
                "tipo_vehiculo_id": tipo_id,
                "tipo_motor_id": motor_id,
                "cilindraje": "1.300 cc",
                "alimentacion": "Carburador",
                "epoca": "clasico",
                "preset_3d": "renault4",
                "color_fabrica": "#90bede",
                "potencia_hp": 45,
            },
        )
        assert res_veh.status_code == 201
        veh_data = res_veh.get_json()
        veh_id = veh_data["id"]
        assert veh_data["epoca"] == "clasico"
        assert veh_data["preset_3d"] == "renault4"

        res_comp = client.post(
            "/api/compatibilidades",
            json={"pieza_id": pieza_id, "modelo_vehiculo_id": veh_id},
        )
        assert res_comp.status_code == 201
        comp_id = res_comp.get_json()["id"]

        res_filtro = client.get(f"/api/piezas?tipo_motor_id={motor_id}")
        assert res_filtro.status_code == 200
        filtradas = res_filtro.get_json()
        assert len(filtradas) == 1
        assert filtradas[0]["id"] == pieza_id
    finally:
        if comp_id:
            client.delete(f"/api/compatibilidades/{comp_id}")
        if veh_id:
            client.delete(f"/api/vehiculos/{veh_id}")
        if pieza_id:
            client.delete(f"/api/piezas/{pieza_id}")
        if cat_id:
            client.delete(f"/api/categorias/{cat_id}")
        with app.app_context():
            for model_cls, obj_id in (
                (Marca, marca_id),
                (TipoVehiculo, tipo_id),
                (TipoMotor, motor_id),
            ):
                if obj_id:
                    obj = db.session.get(model_cls, obj_id)
                    if obj:
                        db.session.delete(obj)
            db.session.commit()
