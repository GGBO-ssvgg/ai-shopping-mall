"""
智选商城 · ProductSku（商品规格 SKU）ORM 模型
"""

from sqlalchemy import Column, Integer, String, DECIMAL, ForeignKey, SmallInteger, JSON
from app.models.base import BaseModel, TimestampMixin


class ProductSku(BaseModel):
    """商品规格 SKU 表"""

    __tablename__ = "product_skus"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="SKU ID")
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, comment="商品ID")
    sku_code = Column(String(50), unique=True, nullable=False, comment="SKU 编码")
    spec = Column(JSON, nullable=False, comment='规格快照 例: {"颜色":"黑","尺寸":"XL"}')
    original_price = Column(DECIMAL(10, 2), nullable=False, comment="原价")
    current_price = Column(DECIMAL(10, 2), nullable=False, comment="当前售价")
    stock_quantity = Column(Integer, nullable=False, default=0, comment="库存数量")
    warning_threshold = Column(Integer, default=20, comment="库存预警阈值")
    danger_threshold = Column(Integer, default=5, comment="库存危险阈值")
    image = Column(String(500), comment="MinIO SKU 图片路径")
    is_active = Column(SmallInteger, default=1, comment="是否启用 (1=是, 0=否)")

    @property
    def stock_status(self) -> str:
        """库存状态：normal / low / danger / sold_out"""
        if self.stock_quantity <= 0:
            return "sold_out"
        if self.stock_quantity <= self.danger_threshold:
            return "danger"
        if self.stock_quantity <= self.warning_threshold:
            return "low"
        return "normal"

    @property
    def discount_rate(self) -> float:
        """折扣率 0-1"""
        if float(self.original_price) <= 0:
            return 0.0
        return round(1 - float(self.current_price) / float(self.original_price), 2)

    def __repr__(self):
        return f"<ProductSku(id={self.id}, code={self.sku_code!r}, price={self.current_price})>"
