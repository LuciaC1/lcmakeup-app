"""Routers HTTP agrupados por recurso."""

from fastapi import APIRouter

from app.api.routes import auth, health, looks, products

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
api_router.include_router(products.router, prefix="/api/v1/products", tags=["products"])
api_router.include_router(looks.router, prefix="/api/v1/looks", tags=["looks"])
