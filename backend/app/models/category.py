"""
智选商城 · Category（商品分类）ORM 模型
"""

from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class Category(BaseModel):
    """商品分类表 — 支持两级树结构"""

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="分类ID")
    name = Column(String(50), nullable=False, comment="分类名称")
    icon = Column(String(200), comment="分类图标")
    parent_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, comment="父分类ID")
    sort_order = Column(Integer, default=0, comment="排序序号")

    # 自引用关系
    parent = relationship("Category", remote_side="Category.id", backref="children")

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name!r}, parent_id={self.parent_id})>"
