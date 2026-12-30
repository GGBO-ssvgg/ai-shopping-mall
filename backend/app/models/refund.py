"""
物流 & 退款 ORM 模型
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, Text, DECIMAL, Enum as SAEnum, Index
from app.models.base import BaseModel


class Shipping(BaseModel):
    __tablename__ = "shipping"

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, unique=True)
    carrier = Column(String(50), nullable=False, comment="快递公司")
    tracking_no = Column(String(50), nullable=False, comment="快递单号")
    shipped_at = Column(DateTime, default=None, comment="发货时间")

    __table_args__ = ({"comment": "物流记录"},)


class Refund(BaseModel):
    __tablename__ = "refunds"

    id = Column(Integer, primary_key=True, autoincrement=True)
    REASON_ENUM = ("quality", "wrong", "damaged", "no_reason", "other")
    STATUS_ENUM = ("pending", "approved", "processing", "done", "rejected")

    refund_no = Column(String(20), nullable=False, unique=True, comment="RF+日期+序列")
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    order_item_id = Column(Integer, ForeignKey("order_items.id"), nullable=False, comment="退哪个商品")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(SAEnum(*REASON_ENUM, name="refund_reason"), nullable=False)
    description = Column(Text)
    refund_amount = Column(DECIMAL(10, 2), nullable=False)
    status = Column(
        SAEnum(*STATUS_ENUM, name="refund_status"),
        nullable=False,
        default="pending",
    )
    reject_reason = Column(String(200))
    approved_at = Column(DateTime)
    completed_at = Column(DateTime)

    __table_args__ = (
        Index("idx_refund_order", "order_id"),
        Index("idx_refund_user", "user_id"),
        Index("idx_refund_status", "status"),
        Index("idx_refund_no", "refund_no"),
        {"comment": "退款单"},
    )
