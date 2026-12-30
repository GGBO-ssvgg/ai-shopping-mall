"""
智选商城 · 管理端 Pydantic Schema
全 camelCase alias，与前端对接。
"""
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field


# ==============================
#  Dashboard
# ==============================

class SalesTrendItem(BaseModel):
    date: str
    amount: float

class AdminDashboard(BaseModel):
    todaySales: float = 0
    todayOrders: int = 0
    newUsers: int = 0
    pageViews: int = 0
    salesTrend: list[SalesTrendItem] = []
    orderStatusDist: dict = {}
    topProducts: list[dict] = []
    aiInsight: str = ""

# ==============================
#  商品管理
# ==============================

class AdminProductBrief(BaseModel):
    id: int
    name: str
    categoryName: Optional[str] = None
    price: float
    stock: int = 0
    sales: int = 0
    isOnSale: bool = True
    stockStatus: str = "ok"   # ok / warning / danger
    createdAt: Optional[datetime] = None

class AdminProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    categoryId: Optional[int] = Field(None, alias="categoryId")
    description: Optional[str] = ""
    brand: Optional[str] = ""
    mainImage: Optional[str] = ""

class AdminProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    categoryId: Optional[int] = Field(None, alias="categoryId")
    description: Optional[str] = None
    brand: Optional[str] = None
    mainImage: Optional[str] = None
    isOnSale: Optional[bool] = None

class ProductStatusToggle(BaseModel):
    isOnSale: bool

class AdminSkuCreate(BaseModel):
    skuCode: str = Field(..., alias="skuCode")
    name: str
    price: float = Field(..., gt=0)
    costPrice: Optional[float] = Field(0, alias="costPrice")
    stockQuantity: int = Field(0, alias="stockQuantity")
    imageUrl: Optional[str] = Field(None, alias="imageUrl")

class AdminSkuUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = Field(None, gt=0)
    costPrice: Optional[float] = Field(None, alias="costPrice")
    stockQuantity: Optional[int] = Field(None, alias="stockQuantity")
    imageUrl: Optional[str] = Field(None, alias="imageUrl")

class StockUpdate(BaseModel):
    stockQuantity: int = Field(..., ge=0, alias="stockQuantity")

# ==============================
#  订单管理
# ==============================

class ShipRequest(BaseModel):
    carrier: str = Field(..., min_length=1)
    trackingNo: str = Field(..., min_length=1, alias="trackingNo")

# ==============================
#  退款审批
# ==============================

class RefundRejectRequest(BaseModel):
    rejectReason: str = Field(..., min_length=1, alias="rejectReason")

class AdminRefundBrief(BaseModel):
    id: int
    orderId: int
    orderNo: Optional[str] = None
    userId: int
    userName: Optional[str] = None
    productName: Optional[str] = None
    refundAmount: float = 0
    reason: str = ""
    status: str = "pending"
    createdAt: Optional[datetime] = None

# ==============================
#  客户管理
# ==============================

class CustomerBrief(BaseModel):
    id: int
    username: str
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    role: str = "buyer"
    totalOrders: int = 0
    totalSpent: float = 0
    lastOrderAt: Optional[datetime] = None
    createdAt: Optional[datetime] = None

class CustomerDetail(CustomerBrief):
    avatar: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    aiPortrait: Optional[str] = Field(None, alias="aiPortrait")
    portraitGeneratedAt: Optional[datetime] = None
