"""
智选商城 · API 路由汇总
注册所有子路由到主路由。
"""

from fastapi import APIRouter
from app.api import auth, products, categories, cart, orders, ai, admin, upload, addresses, favorites, reviews

api_router = APIRouter(prefix="/api/v1")

# ===== 用户端 =====
api_router.include_router(auth.router)
api_router.include_router(addresses.router)   # /api/v1/user/*
api_router.include_router(products.router)
api_router.include_router(categories.router)
api_router.include_router(cart.router)
api_router.include_router(orders.router)
api_router.include_router(favorites.router)   # /api/v1/favorites/*
api_router.include_router(reviews.router)     # /api/v1/reviews/*
api_router.include_router(ai.user_router)     # /api/v1/ai/*

# ===== 文件上传 =====
api_router.include_router(upload.router)        # /api/v1/upload/*

# ===== 管理端 =====
api_router.include_router(admin.router)        # /api/v1/admin/*
api_router.include_router(ai.admin_router)    # /api/v1/admin/ai/*
