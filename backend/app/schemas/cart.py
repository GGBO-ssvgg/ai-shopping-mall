"""
购物车 Pydantic Schema
全 camelCase alias，对齐前端规范
"""

from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field


class CartItemCreate(BaseModel):
    skuId: int
    quantity: int = Field(default=1, ge=1)

    model_config = {"populate_by_name": True}


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1)

    model_config = {"populate_by_name": True}


class CartItemOut(BaseModel):
    id: int
    skuId: int
    productId: int
    productName: str
    skuSpec: dict
    currentPrice: float
    originalPrice: float
    productImage: Optional[str] = None
    quantity: int
    stockQuantity: int
    canCheckout: bool
    warning: Optional[str] = None
    createdAt: datetime

    model_config = {"populate_by_name": True, "from_attributes": True}


class CartCheckResult(BaseModel):
    canCheckout: bool
    warning: Optional[str] = None

    model_config = {"populate_by_name": True}
