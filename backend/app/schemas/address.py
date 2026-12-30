"""
智选商城 · 收货地址 Pydantic Schema
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class AddressBase(BaseModel):
    """地址基础字段"""
    receiverName: str = Field(..., alias="receiver_name", max_length=50)
    phone: str = Field(..., max_length=20)
    province: str = Field(..., max_length=20)
    city: str = Field(..., max_length=20)
    district: str = Field(..., max_length=20)
    detail: str = Field(..., max_length=200)
    isDefault: bool = Field(default=False, alias="is_default")

    model_config = {"populate_by_name": True}


class AddressCreate(AddressBase):
    """新增地址请求"""
    pass


class AddressUpdate(AddressBase):
    """更新地址请求"""
    pass


class AddressOut(AddressBase):
    """地址响应"""
    id: int
    createdAt: Optional[datetime] = Field(default=None, alias="created_at")
    updatedAt: Optional[datetime] = Field(default=None, alias="updated_at")

    model_config = {"populate_by_name": True, "from_attributes": True}
