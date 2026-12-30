"""
订单 & 退款 Pydantic Schema
全 camelCase alias，对齐前端规范
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ──── 订单项 ────

class OrderItemOut(BaseModel):
    id: int
    skuId: int
    productName: str
    skuSpec: dict
    unitPrice: float
    quantity: int
    subtotal: float
    productImage: Optional[str] = None

    model_config = {"populate_by_name": True, "from_attributes": True}


# ──── 订单创建 ────

class OrderCreate(BaseModel):
    cartItemIds: List[int] = Field(min_length=1)
    addressId: Optional[int] = None
    remark: Optional[str] = Field(default=None, max_length=200)

    model_config = {"populate_by_name": True}


class OrderCreateOut(BaseModel):
    orderId: int
    orderNo: str
    paymentAmount: float
    expireAt: datetime

    model_config = {"populate_by_name": True}


# ──── 订单支付 ────

class OrderPay(BaseModel):
    paymentMethod: str = Field(pattern="^(wechat|alipay|bank)$")

    model_config = {"populate_by_name": True}


# ──── 订单详情 ────

class OrderDetailOut(BaseModel):
    id: int
    orderNo: str
    status: str
    totalAmount: float
    discountAmount: float
    paymentAmount: float
    paymentMethod: Optional[str] = None
    shippingAddress: dict
    contactPhone: str
    contactName: str
    remark: Optional[str] = None
    paidAt: Optional[datetime] = None
    shippedAt: Optional[datetime] = None
    deliveredAt: Optional[datetime] = None
    cancelledAt: Optional[datetime] = None
    expireAt: Optional[datetime] = None
    createdAt: datetime
    items: List[OrderItemOut] = []
    shipping: Optional[dict] = None

    model_config = {"populate_by_name": True, "from_attributes": True}


# ──── 订单列表项 ────

class OrderBriefOut(BaseModel):
    id: int
    orderNo: str
    status: str
    totalAmount: float
    paymentAmount: float
    contactName: str
    items: List[OrderItemOut] = []
    createdAt: datetime

    model_config = {"populate_by_name": True, "from_attributes": True}


# ──── 退款 ────

class RefundCreate(BaseModel):
    orderId: int
    orderItemId: int
    reason: str = Field(pattern="^(quality|wrong|damaged|no_reason|other)$")
    description: Optional[str] = None
    refundAmount: float = Field(gt=0)

    model_config = {"populate_by_name": True}


class RefundOut(BaseModel):
    id: int
    refundNo: str
    orderId: int
    orderItemId: int
    reason: str
    description: Optional[str] = None
    refundAmount: float
    status: str
    rejectReason: Optional[str] = None
    createdAt: datetime

    model_config = {"populate_by_name": True, "from_attributes": True}
