"""
智选商城 · Review（评价）ORM 模型
注意：Review 表仅含 created_at，无 updated_at。不继承 TimestampMixin。
"""

from datetime import datetime
from sqlalchemy import Column, Integer, Text, SmallInteger, JSON, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship, Mapped, mapped_column
from database import Base


class Review(Base):
    """评价表"""

    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="评价ID")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户ID")
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, comment="商品ID")
    order_item_id = Column(Integer, ForeignKey("order_items.id"), nullable=True, comment="订单商品ID")
    rating = Column(SmallInteger, nullable=False, comment="评分 (1-5)")
    content = Column(Text, comment="评价内容")
    images = Column(JSON, comment="MinIO 图片路径数组")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), comment="创建时间",
    )

    # 关系
    user = relationship("User", lazy="selectin")
    product = relationship("Product", back_populates="reviews", lazy="selectin")

    def __repr__(self):
        return f"<Review(id={self.id}, rating={self.rating}, user_id={self.user_id})>"
