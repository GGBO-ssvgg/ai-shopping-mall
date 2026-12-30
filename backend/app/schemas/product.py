"""
智选商城 · 商品模块 Pydantic Schema
所有响应字段使用 camelCase，与前端对接。
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


# ============================================
# 分类
# ============================================

class CategoryNode(BaseModel):
    """分类树节点（含子分类）"""
    id: int
    name: str
    icon: Optional[str] = None
    parentId: Optional[int] = Field(default=None, alias="parent_id")  # noqa
    sortOrder: int = Field(default=0, alias="sort_order")
    children: list["CategoryNode"] = Field(default_factory=list)

    class Config:
        populate_by_name = True


class CategoryBrief(BaseModel):
    """分类简要信息"""
    id: int
    name: str
    icon: Optional[str] = None

    class Config:
        from_attributes = True


# ============================================
# SKU
# ============================================

class SkuBrief(BaseModel):
    """SKU 简要信息（列表用）"""
    id: int
    skuCode: str = Field(alias="sku_code")
    spec: dict
    currentPrice: float = Field(alias="current_price")
    originalPrice: float = Field(alias="original_price")
    stockQuantity: int = Field(alias="stock_quantity")
    image: Optional[str] = None
    stockStatus: str = "normal"
    discountRate: float = 0.0

    class Config:
        populate_by_name = True


# ============================================
# 商品列表项
# ============================================

class ProductBrief(BaseModel):
    """商品列表项"""
    id: int
    name: str
    brand: Optional[str] = None
    mainImage: Optional[str] = Field(default=None, alias="main_image")
    avgRating: float = Field(default=0, alias="avg_rating")
    reviewCount: int = Field(default=0, alias="review_count")
    salesCount: int = Field(default=0, alias="sales_count")
    tags: Optional[list] = None
    minPrice: Optional[float] = None        # 最低 SKU 售价（运行时填入）
    maxPrice: Optional[float] = None        # 最高 SKU 售价（运行时填入）
    category: Optional[CategoryBrief] = None

    class Config:
        populate_by_name = True


# ============================================
# 商品详情
# ============================================

class ReviewSummaryData(BaseModel):
    """AI 评价总结数据"""
    content: str
    keywords: Optional[dict] = None


class ProductDetail(BaseModel):
    """商品详情"""
    id: int
    name: str
    brand: Optional[str] = None
    description: Optional[str] = None
    mainImage: Optional[str] = Field(default=None, alias="main_image")
    detailImages: Optional[list] = Field(default=None, alias="detail_images")
    tags: Optional[list] = None
    avgRating: float = Field(default=0, alias="avg_rating")
    reviewCount: int = Field(default=0, alias="review_count")
    salesCount: int = Field(default=0, alias="sales_count")
    isOnSale: bool = Field(default=True, alias="is_on_sale")  # noqa
    category: Optional[CategoryBrief] = None
    skus: list[SkuBrief] = Field(default_factory=list)
    reviewSummary: Optional[ReviewSummaryData] = None
    createdAt: Optional[datetime] = Field(default=None, alias="created_at")

    class Config:
        populate_by_name = True


# ============================================
# 商品搜索 & 筛选
# ============================================

class ProductFilterParams(BaseModel):
    """商品列表筛选参数"""
    keyword: Optional[str] = None
    categoryId: Optional[int] = Field(default=None, alias="categoryId")
    sortBy: Optional[str] = Field(default=None, alias="sortBy")  # price_asc|price_desc|sales|rating|newest
    minPrice: Optional[float] = Field(default=None, alias="minPrice")
    maxPrice: Optional[float] = Field(default=None, alias="maxPrice")
    brand: Optional[str] = None
    pageNum: int = Field(default=1, ge=1, alias="pageNum")
    pageSize: int = Field(default=20, ge=1, le=100, alias="pageSize")

    class Config:
        populate_by_name = True


# ============================================
# 评价
# ============================================

class ReviewBrief(BaseModel):
    """评价简要信息"""
    id: int
    rating: int
    content: Optional[str] = None
    images: Optional[list] = None
    createdAt: Optional[datetime] = Field(default=None, alias="created_at")
    user: Optional[dict] = None       # { id, nickname, avatar }

    class Config:
        populate_by_name = True
        from_attributes = True
