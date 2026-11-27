"""Actualiza el default de products.status de 'active' a 'sin_abrir'.

Revision ID: 0002_update_status_default
Revises: 0001_init_schema
Create Date: 2026-11-27 16:40:00
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0002_update_status_default"
down_revision: str | Sequence[str] | None = "0001_init_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Cambia el server_default de products.status a 'sin_abrir'."""
    op.alter_column(
        "products",
        "status",
        server_default="sin_abrir",
    )


def downgrade() -> None:
    """Restaura el server_default de products.status a 'active'."""
    op.alter_column(
        "products",
        "status",
        server_default="active",
    )
