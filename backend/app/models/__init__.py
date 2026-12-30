"""
智选商城 · 所有 ORM 模型注册
导入所有模型，确保 Base.metadata 包含全部表。
"""

from app.models.base import BaseModel
from app.models.user import User
from app.models.category import Category
from app.models.product import Product
from app.models.product_sku import ProductSku
from app.models.review import Review
from app.models.address import Address
from app.models.favorite import Favorite
from app.models.cart import CartItem
from app.models.order import Order, OrderItem
from app.models.refund import Shipping, Refund
from app.models.ai import (
    DifyApp,
    AiChatSession,
    AiChatMessage,
    AiCallLog,
    ReviewSummary,
    CopywritingRecord,
    InsightReport,
)

__all__ = [
    "BaseModel",
    "User",
    "Category",
    "Product",
    "ProductSku",
    "Review",
    "Address",
    "Favorite",
    "CartItem",
    "Order",
    "OrderItem",
    "Shipping",
    "Refund",
    "DifyApp",
    "AiChatSession",
    "AiChatMessage",
    "AiCallLog",
    "ReviewSummary",
    "CopywritingRecord",
    "InsightReport",
]
