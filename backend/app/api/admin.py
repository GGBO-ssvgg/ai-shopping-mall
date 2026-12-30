"""
智选商城 · 管理端 API 路由
Dashboard / 商品管理 / 订单管理 / 退款审批 / 客户管理
"""
import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.deps import get_db, get_merchant_user
from app.models.user import User
from app.schemas.common import ApiResponse, ListData
from app.schemas.admin import (
    AdminDashboard,
    AdminProductCreate, AdminProductUpdate, ProductStatusToggle,
    AdminSkuCreate, AdminSkuUpdate, StockUpdate,
    ShipRequest, RefundRejectRequest,
)
from app.services.admin_service import AdminService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin", tags=["管理端"])


# ==============================
#  Dashboard
# ==============================

@router.get("/dashboard")
def dashboard(
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    data = AdminService.get_dashboard(db)
    return ApiResponse(data=AdminDashboard(**data))


# ==============================
#  商品管理
# ==============================

@router.get("/products")
def list_products(
    status: Optional[str] = Query(None, description="on/off/warning"),
    keyword: Optional[str] = Query(None),
    pageNum: int = Query(1, ge=1),
    pageSize: int = Query(20, ge=1, le=100),
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    result = AdminService.list_products(db, status=status, keyword=keyword, page=pageNum, page_size=pageSize)
    return ApiResponse(data=ListData(**result))


@router.post("/products")
def create_product(
    body: AdminProductCreate,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    data = body.model_dump(by_alias=True)
    product = AdminService.create_product(db, data)
    return ApiResponse(data={"id": product.id}, message="商品创建成功")


@router.put("/products/{product_id}")
def update_product(
    product_id: int,
    body: AdminProductUpdate,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    data = body.model_dump(by_alias=True, exclude_none=True)
    AdminService.update_product(db, product_id, data)
    return ApiResponse(message="商品更新成功")


@router.put("/products/{product_id}/status")
def toggle_product_status(
    product_id: int,
    body: ProductStatusToggle,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    AdminService.toggle_product_status(db, product_id, body.isOnSale)
    return ApiResponse(message="上下架成功" if body.isOnSale else "已下架")


@router.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    AdminService.delete_product(db, product_id)
    return ApiResponse(message="商品已删除")


@router.post("/products/{product_id}/skus")
def create_sku(
    product_id: int,
    body: AdminSkuCreate,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    data = body.model_dump(by_alias=True)
    sku = AdminService.create_sku(db, product_id, data)
    return ApiResponse(data={"id": sku.id}, message="SKU 创建成功")


@router.put("/skus/{sku_id}")
def update_sku(
    sku_id: int,
    body: AdminSkuUpdate,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    data = body.model_dump(by_alias=True, exclude_none=True)
    AdminService.update_sku(db, sku_id, data)
    return ApiResponse(message="SKU 更新成功")


@router.put("/skus/{sku_id}/stock")
def update_stock(
    sku_id: int,
    body: StockUpdate,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    AdminService.update_sku(db, sku_id, {"stockQuantity": body.stockQuantity})
    return ApiResponse(message="库存更新成功")


# ==============================
#  订单管理
# ==============================

@router.get("/orders")
def list_orders(
    status: Optional[str] = Query(None),
    pageNum: int = Query(1, ge=1),
    pageSize: int = Query(20, ge=1, le=100),
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    result = AdminService.list_orders(db, status=status, page=pageNum, page_size=pageSize)
    return ApiResponse(data=ListData(**result))


@router.post("/orders/{order_id}/ship")
def ship_order(
    order_id: int,
    body: ShipRequest,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    AdminService.ship_order(db, order_id, body.carrier, body.trackingNo)
    return ApiResponse(message="发货成功")


# ==============================
#  退款审批
# ==============================

@router.get("/refunds")
def list_refunds(
    status: Optional[str] = Query(None),
    pageNum: int = Query(1, ge=1),
    pageSize: int = Query(20, ge=1, le=100),
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    result = AdminService.list_refunds(db, status=status, page=pageNum, page_size=pageSize)
    return ApiResponse(data=ListData(**result))


@router.post("/refunds/{refund_id}/approve")
def approve_refund(
    refund_id: int,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    AdminService.approve_refund(db, refund_id)
    return ApiResponse(message="已同意退款")


@router.post("/refunds/{refund_id}/reject")
def reject_refund(
    refund_id: int,
    body: RefundRejectRequest,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    AdminService.reject_refund(db, refund_id, body.rejectReason)
    return ApiResponse(message="已拒绝退款")


@router.post("/refunds/{refund_id}/complete")
def complete_refund(
    refund_id: int,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    AdminService.complete_refund(db, refund_id)
    return ApiResponse(message="退款已完成")


# ==============================
#  客户管理
# ==============================

@router.get("/customers")
def list_customers(
    keyword: Optional[str] = Query(None),
    pageNum: int = Query(1, ge=1),
    pageSize: int = Query(20, ge=1, le=100),
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    result = AdminService.list_customers(db, keyword=keyword, page=pageNum, page_size=pageSize)
    return ApiResponse(data=ListData(**result))


@router.get("/customers/{customer_id}")
def get_customer(
    customer_id: int,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    detail = AdminService.get_customer_detail(db, customer_id)
    return ApiResponse(data=detail)
