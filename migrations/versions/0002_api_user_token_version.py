"""Añade versión de credenciales para revocar tokens existentes."""

from alembic import op
import sqlalchemy as sa

revision = "0002_api_user_token_version"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "api_users",
        sa.Column(
            "token_version",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )
    op.alter_column("api_users", "token_version", server_default=None)


def downgrade() -> None:
    op.drop_column("api_users", "token_version")
