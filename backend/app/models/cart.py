"""
购物车 ORM 模型
cart_items: 用户购物车，同 SKU 不可重复（UNIQUE uq_cart_user_sku）
"""

from sqlalchemy import Column, Integer, DateTime, ForeignKey, UniqueConstraint, Index, func
from app.models.base import BaseModel


class CartItem(BaseModel):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    sku_id = Column(Integer, ForeignKey("product_skus.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False, default=1)

    __table_args__ = (
        UniqueConstraint("user_id", "sku_id", name="uq_cart_user_sku"),
        Index("idx_cart_user", "user_id"),
        Index("idx_cart_created", "created_at"),
        {"comment": "购物车"},
    )
