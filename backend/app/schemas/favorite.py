"""
智选商城 · 收藏 Pydantic Schema
"""

from datetime import datetime
from pydantic import BaseModel, Field


class FavoriteCreate(BaseModel):
    """收藏请求"""
    productId: int = Field(..., alias="productId")

    model_config = {"populate_by_name": True}


class FavoriteOut(BaseModel):
    """收藏响应（含商品简要信息）"""
    id: int
    productId: int = Field(..., alias="product_id")
    productName: str = Field(..., alias="name")
    brand: str | None = None
    mainImage: str | None = Field(default=None, alias="main_image")
    minPrice: float | None = None
    maxPrice: float | None = None
    avgRating: float = Field(default=0, alias="avg_rating")
    createdAt: datetime = Field(..., alias="created_at")

    model_config = {"populate_by_name": True, "from_attributes": True}
