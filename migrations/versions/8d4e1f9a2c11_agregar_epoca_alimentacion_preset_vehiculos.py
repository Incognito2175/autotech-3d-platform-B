"""agregar epoca alimentacion y preset 3d a vehiculos

Revision ID: 8d4e1f9a2c11
Revises: 7f3a9c2e1b04
Create Date: 2026-12-21 20:10:00.000000

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "8d4e1f9a2c11"
down_revision = "7f3a9c2e1b04"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "modelos_vehiculo",
        sa.Column("alimentacion", sa.String(length=80), nullable=True),
    )
    op.add_column(
        "modelos_vehiculo",
        sa.Column("epoca", sa.String(length=30), nullable=True),
    )
    op.add_column(
        "modelos_vehiculo",
        sa.Column("preset_3d", sa.String(length=60), nullable=True),
    )
    op.add_column(
        "modelos_vehiculo",
        sa.Column("color_fabrica", sa.String(length=30), nullable=True),
    )


def downgrade():
    op.drop_column("modelos_vehiculo", "color_fabrica")
    op.drop_column("modelos_vehiculo", "preset_3d")
    op.drop_column("modelos_vehiculo", "epoca")
    op.drop_column("modelos_vehiculo", "alimentacion")
