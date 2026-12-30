"""
智选商城 · Product（商品）ORM 模型
"""

from sqlalchemy import Column, Integer, String, Text, DECIMAL, ForeignKey, SmallInteger, JSON, Index
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.models.base import BaseModel


class Product(BaseModel):
    """商品表"""

    __tablename__ = "products"
    __table_args__ = (
        Index("idx_prod_sales", "sales_count"),
        Index("idx_prod_rating", "avg_rating"),
        # FULLTEXT 索引由 DDL 层面管理，ORM 不重复声明
    )

    id = Column(Integer, primary_key=True, autoincrement=True, comment="商品ID")
    name = Column(String(200), nullable=False, comment="商品名称")
    brand = Column(String(50), comment="品牌")
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False, comment="分类ID")
    description = Column(Text, comment="商品描述")
    main_image = Column(String(500), comment="MinIO 主图路径")
    detail_images = Column(JSON, comment="MinIO 详情图路径数组")
    sales_count = Column(Integer, default=0, comment="销量")
    avg_rating = Column(DECIMAL(2, 1), default=0, comment="平均评分")
    review_count = Column(Integer, default=0, comment="评价数")
    tags = Column(JSON, comment="AI 标签")
    is_on_sale = Column(SmallInteger, default=1, comment="是否上架 (1=是, 0=否)")

    # 关系
    category = relationship("Category", backref="products")
    skus = relationship("ProductSku", backref="product", lazy="selectin", order_by="ProductSku.id")
    reviews = relationship("Review", back_populates="product", lazy="dynamic")

    def __repr__(self):
        return f"<Product(id={self.id}, name={self.name!r}, on_sale={self.is_on_sale})>"
