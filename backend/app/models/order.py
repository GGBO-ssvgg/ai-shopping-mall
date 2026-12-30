"""
订单 ORM 模型
orders: 订单主表   order_items: 订单商品快照
"""

from sqlalchemy import (
    Column, Integer, String, DECIMAL, DateTime, ForeignKey, JSON, Enum as SAEnum, Index,
)
from app.models.base import BaseModel


class Order(BaseModel):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    STATUS_ENUM = ("pending", "paid", "shipped", "delivered", "completed", "cancelled")

    order_no = Column(String(20), nullable=False, unique=True, comment="ZM+日期+序列")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(
        SAEnum(*STATUS_ENUM, name="order_status"),
        nullable=False,
        default="pending",
    )
    total_amount = Column(DECIMAL(10, 2), nullable=False)
    discount_amount = Column(DECIMAL(10, 2), default=0)
    payment_amount = Column(DECIMAL(10, 2), nullable=False)
    payment_method = Column(String(20))
    shipping_address = Column(JSON, nullable=False, comment="收货地址快照")
    contact_phone = Column(String(20), nullable=False)
    contact_name = Column(String(50), nullable=False)
    remark = Column(String(200))
    paid_at = Column(DateTime)
    shipped_at = Column(DateTime)
    delivered_at = Column(DateTime)
    cancelled_at = Column(DateTime)
    expire_at = Column(DateTime, comment="支付过期时间")

    __table_args__ = (
        Index("idx_order_user", "user_id"),
        Index("idx_order_status", "status"),
        Index("idx_order_no", "order_no"),
        Index("idx_order_expire", "expire_at"),
        {"comment": "订单"},
    )


class OrderItem(BaseModel):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False)
    sku_id = Column(Integer, ForeignKey("product_skus.id"), nullable=False)
    product_name = Column(String(200), nullable=False, comment="快照")
    sku_spec = Column(JSON, nullable=False, comment="规格快照")
    unit_price = Column(DECIMAL(10, 2), nullable=False, comment="单价快照")
    quantity = Column(Integer, nullable=False)
    subtotal = Column(DECIMAL(10, 2), nullable=False)
    product_image = Column(String(500), comment="商品图快照")

    __table_args__ = (
        Index("idx_oi_order", "order_id"),
        {"comment": "订单商品"},
    )
