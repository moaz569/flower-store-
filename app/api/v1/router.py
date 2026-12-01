from fastapi import APIRouter

from app.api.v1.endpoints import (
    auth,
    cart,
    categories,
    health,
    marketing,
    orders,
    payments,
    products,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(categories.router)
api_router.include_router(products.router)
api_router.include_router(cart.router)
api_router.include_router(orders.router)
api_router.include_router(payments.router)
api_router.include_router(marketing.router)
