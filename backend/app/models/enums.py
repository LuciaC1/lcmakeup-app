"""Enums de dominio para productos de maquillaje."""

from enum import StrEnum


class ProductCategory(StrEnum):
    """Categorías válidas de productos de maquillaje."""

    BASE = "base"
    CORRECTOR = "corrector"
    RUBOR = "rubor"
    BRONCEADOR = "bronceador"
    ILUMINADOR = "iluminador"
    SOMBRA = "sombra"
    DELINEADOR = "delineador"
    MASCARA = "mascara"
    CEJAS = "cejas"
    LABIAL = "labial"
    SKINCARE = "skincare"
    BROCHAS = "brochas"
    OTRO = "otro"


class ProductStatus(StrEnum):
    """Estados posibles de un producto en el inventario."""

    SIN_ABRIR = "sin_abrir"
    EN_USO = "en_uso"
    TERMINADO = "terminado"
