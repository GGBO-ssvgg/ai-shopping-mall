"""
智选商城 · 评价 Pydantic Schema
"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    """发表评价请求"""
    productId: int = Field(..., alias="productId")
    orderItemId: int = Field(..., alias="orderItemId")
    rating: int = Field(..., ge=1, le=5)
    content: Optional[str] = Field(default=None, max_length=2000)
    images: Optional[list[str]] = Field(default_factory=list)

    model_config = {"populate_by_name": True}


class ReviewOut(BaseModel):
    """评价响应"""
    id: int
    productId: int = Field(..., alias="product_id")
    userId: int = Field(..., alias="user_id")
    rating: int
    content: Optional[str] = None
    images: Optional[list[str]] = None
    createdAt: datetime = Field(..., alias="created_at")

    model_config = {"populate_by_name": True, "from_attributes": True}
