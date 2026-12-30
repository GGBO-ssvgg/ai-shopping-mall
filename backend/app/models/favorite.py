"""
智选商城 · 收藏 ORM 模型
"""

from sqlalchemy import Column, Integer, ForeignKey, UniqueConstraint
from app.models.base import BaseModel


class Favorite(BaseModel):
    """收藏表"""

    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="收藏ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="用户ID")
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, comment="商品ID")

    __table_args__ = (
        UniqueConstraint("user_id", "product_id", name="uq_fav_user_prod"),
        {"comment": "收藏"},
    )

    def __repr__(self):
        return f"<Favorite(id={self.id}, user_id={self.user_id}, product_id={self.product_id})>"
