"""Crea las tablas iniciales de usuarios y registros de ventas.

La revisión es compatible con instalaciones que ya crearon las tablas
mediante SQLAlchemy create_all: en ese caso no vuelve a crearlas.
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    existing_tables = set(inspect(bind).get_table_names())

    if "sale_records" not in existing_tables:
        op.create_table(
            "sale_records",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("producto", sa.String(length=150), nullable=False),
            sa.Column("tienda", sa.String(length=100), nullable=False),
            sa.Column("total_vendido", sa.Float(), nullable=False),
            sa.Column("nivel_demanda", sa.String(length=20), nullable=False),
            sa.Column("cantidad_vendida", sa.Float(), nullable=False),
            sa.Column("es_fin_de_semana", sa.Integer(), nullable=True),
            sa.Column("promocion", sa.String(length=100), nullable=True),
            sa.Column("es_campana_comercial", sa.Integer(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_sale_records_id", "sale_records", ["id"], unique=False)
        op.create_index("ix_sale_records_producto", "sale_records", ["producto"], unique=False)
        op.create_index("ix_sale_records_tienda", "sale_records", ["tienda"], unique=False)

    if "api_users" not in existing_tables:
        op.create_table(
            "api_users",
            sa.Column("id", sa.Integer(), nullable=False),
            sa.Column("username", sa.String(length=80), nullable=False),
            sa.Column("hashed_password", sa.String(length=255), nullable=False),
            sa.Column("role", sa.String(length=20), nullable=False),
            sa.Column("is_active", sa.Boolean(), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.PrimaryKeyConstraint("id"),
        )
        op.create_index("ix_api_users_id", "api_users", ["id"], unique=False)
        op.create_index("ix_api_users_username", "api_users", ["username"], unique=True)


def downgrade() -> None:
    bind = op.get_bind()
    existing_tables = set(inspect(bind).get_table_names())

    # Esta revisión puede adoptarse sobre bases existentes. Por seguridad,
    # el downgrade no elimina tablas que podrían contener datos previos.
    if "api_users" in existing_tables:
        op.drop_index("ix_api_users_username", table_name="api_users")
        op.drop_index("ix_api_users_id", table_name="api_users")
        op.drop_table("api_users")

    if "sale_records" in existing_tables:
        op.drop_index("ix_sale_records_tienda", table_name="sale_records")
        op.drop_index("ix_sale_records_producto", table_name="sale_records")
        op.drop_index("ix_sale_records_id", table_name="sale_records")
        op.drop_table("sale_records")
