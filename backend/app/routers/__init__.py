"""Router API v1. Mỗi module thêm router của mình ở đây (prefix theo docs/api/openapi.yaml):

api_router.include_router(auth.router)            # Trần Quốc Tuấn – U1-U4: /auth, /users
api_router.include_router(products.router)        # Trần Ngọc Tuấn – U5, A1: /categories, /products
api_router.include_router(inventory.router)       # Trần Ngọc Tuấn – A2: /inventory
api_router.include_router(cart.router)            # Nguyễn Thế Châu – U6: /cart
api_router.include_router(orders.router)          # Nguyễn Thế Châu – U7, U8, A3: /orders, /admin/orders
api_router.include_router(payments.router)        # Nguyễn Thế Châu – U7: /payments
api_router.include_router(reviews.router)         # Lê Hoàng Việt – U9: /reviews
api_router.include_router(promotions.router)      # Lê Hoàng Việt – A4: /promotions, /admin/promotions
api_router.include_router(reports.router)         # Lê Hoàng Việt – A5: /admin/reports
api_router.include_router(try_on.router)          # Trần Quốc Tuấn – U10: /try-on
api_router.include_router(recommendations.router) # Trần Quốc Tuấn – U11: /recommendations, /activities
"""

from fastapi import APIRouter

from app.routers import (
    auth,
    cart,
    health,
    inventory,
    orders,
    payments,
    products,
    promotions,
    recommendations,
    reports,
    reviews,
    users,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(products.router)
api_router.include_router(inventory.router)
api_router.include_router(orders.router)
api_router.include_router(cart.router)
api_router.include_router(payments.router)
api_router.include_router(recommendations.router)
api_router.include_router(reviews.router)
api_router.include_router(promotions.router)
api_router.include_router(reports.router)
