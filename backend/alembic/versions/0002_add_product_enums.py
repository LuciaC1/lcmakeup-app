"""Migración 0002: cambiar category y status de String a Enum no-nativo.

Revision ID: 0002_add_product_enums
Revises: 0001_init_schema
Create Date: 2026-11-25 17:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0002_add_product_enums"
down_revision: str | Sequence[str] | None = "0001_init_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# Valores válidos para cada enum (usado para la restricción CHECK)
CATEGORY_VALUES = [
    "base", "corrector", "rubor", "bronceador", "iluminador",
    "sombra", "delineador", "mascara", "cejas", "labial",
    "skincare", "brochas", "otro",
]

STATUS_VALUES = ["sin_abrir", "en_uso", "terminado"]


def upgrade() -> None:
    """Reemplaza columnas String por VARCHAR con CHECK constraint para simular enum."""
    # Actualizar datos existentes al valor por defecto del nuevo enum
    op.execute("UPDATE products SET status = 'sin_abrir' WHERE status NOT IN ('sin_abrir', 'en_uso', 'terminado')")
    op.execute("UPDATE products SET category = 'otro' WHERE category NOT IN ('base', 'corrector', 'rubor', 'bronceador', 'iluminador', 'sombra', 'delineador', 'mascara', 'cejas', 'labial', 'skincare', 'brochas', 'otro')")

    # Agregar restricciones CHECK para validar los valores de enum a nivel de BD
    op.create_check_constraint(
        "ck_products_category",
        "products",
        sa.column("category").in_(CATEGORY_VALUES),
    )
    op.create_check_constraint(
        "ck_products_status",
        "products",
        sa.column("status").in_(STATUS_VALUES),
    )

    # Cambiar el server_default de status
    op.alter_column(
        "products",
        "status",
        server_default="sin_abrir",
        existing_type=sa.String(length=50),
        existing_nullable=False,
    )


def downgrade() -> None:
    """Revierte las restricciones CHECK de enum."""
    op.drop_constraint("ck_products_category", "products", type_="check")
    op.drop_constraint("ck_products_status", "products", type_="check")
    op.alter_column(
        "products",
        "status",
        server_default="active",
        existing_type=sa.String(length=50),
        existing_nullable=False,
    )
