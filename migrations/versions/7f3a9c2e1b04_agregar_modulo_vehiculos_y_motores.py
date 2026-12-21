"""agregar modulo vehiculos y motores

Revision ID: 7f3a9c2e1b04
Revises: 6425c1e8d890
Create Date: 2026-12-21 16:15:00.000000

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "7f3a9c2e1b04"
down_revision = "6425c1e8d890"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "marcas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=100), nullable=False),
        sa.Column("pais_origen", sa.String(length=80), nullable=True),
        sa.Column("logo_url", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre"),
    )
    op.create_table(
        "tipos_vehiculo",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=80), nullable=False),
        sa.Column("slug", sa.String(length=80), nullable=False),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("ejes_tipicos", sa.Integer(), nullable=True),
        sa.Column("icono", sa.String(length=50), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("nombre"),
        sa.UniqueConstraint("slug"),
    )
    op.create_table(
        "tipos_motor",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=100), nullable=False),
        sa.Column("codigo", sa.String(length=50), nullable=False),
        sa.Column("combustible", sa.String(length=50), nullable=False),
        sa.Column("arquitectura", sa.String(length=80), nullable=True),
        sa.Column("cilindrada_tipica", sa.String(length=50), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("codigo"),
        sa.UniqueConstraint("nombre"),
    )
    op.create_table(
        "modelos_vehiculo",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=120), nullable=False),
        sa.Column("anio_inicio", sa.Integer(), nullable=True),
        sa.Column("anio_fin", sa.Integer(), nullable=True),
        sa.Column("marca_id", sa.Integer(), nullable=False),
        sa.Column("tipo_vehiculo_id", sa.Integer(), nullable=False),
        sa.Column("tipo_motor_id", sa.Integer(), nullable=False),
        sa.Column("cilindraje", sa.String(length=50), nullable=True),
        sa.Column("potencia_hp", sa.Integer(), nullable=True),
        sa.Column("torque_nm", sa.Integer(), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("imagen_url", sa.String(length=500), nullable=True),
        sa.Column("modelo_3d_url", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["marca_id"], ["marcas.id"]),
        sa.ForeignKeyConstraint(["tipo_motor_id"], ["tipos_motor.id"]),
        sa.ForeignKeyConstraint(["tipo_vehiculo_id"], ["tipos_vehiculo.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "marca_id",
            "nombre",
            "tipo_motor_id",
            name="uq_modelo_marca_nombre_motor",
        ),
    )
    op.create_table(
        "compatibilidad_piezas",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("pieza_id", sa.Integer(), nullable=False),
        sa.Column("modelo_vehiculo_id", sa.Integer(), nullable=False),
        sa.Column("posicion", sa.String(length=100), nullable=True),
        sa.Column("notas", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["modelo_vehiculo_id"], ["modelos_vehiculo.id"]),
        sa.ForeignKeyConstraint(["pieza_id"], ["piezas.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "pieza_id",
            "modelo_vehiculo_id",
            name="uq_compatibilidad_pieza_modelo",
        ),
    )


def downgrade():
    op.drop_table("compatibilidad_piezas")
    op.drop_table("modelos_vehiculo")
    op.drop_table("tipos_motor")
    op.drop_table("tipos_vehiculo")
    op.drop_table("marcas")
