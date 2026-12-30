"""
订单 & 退款 API 路由
"""

import logging
from typing import Optional
from fastapi import APIRouter, Depends, Query

from app.deps import get_db, get_current_user
from app.schemas.common import ApiResponse
from app.schemas.order import OrderCreate, OrderPay, RefundCreate
from app.services.order_service import OrderService
from app.services.ws_manager import push_to_user_sync
from app.middleware.error_handler import AppException, NotFoundException

logger = logging.getLogger(__name__)
router = APIRouter(tags=["订单"])


# ─── 订单 ───

@router.post("/orders", status_code=201)
def create_order(
    data: OrderCreate,
    db=Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        result = OrderService.create_order(db, user.id, data)
        return ApiResponse(code=201, data=result.model_dump())
    except ValueError as e:
        raise AppException(code=400, message=str(e))


@router.get("/orders")
def list_orders(
    status: Optional[str] = Query(None, pattern="^(pending|paid|shipped|delivered|completed|cancelled)$"),
    pageNum: int = Query(1, ge=1),
    pageSize: int = Query(10, ge=1, le=50),
    db=Depends(get_db),
    user=Depends(get_current_user),
):
    items, total = OrderService.list_orders(db, user.id, status, pageNum, pageSize)
    return ApiResponse(
        code=200,
        data={"items": items, "total": total, "pageNum": pageNum, "pageSize": pageSize},
    )


@router.get("/orders/{order_id}")
def get_order(order_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    try:
        detail = OrderService.get_order_detail(db, order_id, user.id)
        return ApiResponse(code=200, data=detail)
    except ValueError as e:
        raise NotFoundException(message=str(e))


@router.post("/orders/{order_id}/pay")
def pay_order(
    order_id: int,
    data: OrderPay,
    db=Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        OrderService.pay_order(db, order_id, user.id, data)
        push_to_user_sync(user.id, "order_status", {
            "orderId": order_id,
            "status": "paid",
            "message": "支付成功，商家正在备货",
        })
        return ApiResponse(code=200, data=None)
    except ValueError as e:
        raise AppException(code=400, message=str(e))


@router.post("/orders/{order_id}/cancel")
def cancel_order(order_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    try:
        OrderService.cancel_order(db, order_id, user.id)
        push_to_user_sync(user.id, "order_status", {
            "orderId": order_id,
            "status": "cancelled",
            "message": "订单已取消",
        })
        return ApiResponse(code=200, data=None)
    except ValueError as e:
        raise AppException(code=400, message=str(e))


@router.post("/orders/{order_id}/confirm")
def confirm_receipt(order_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    try:
        OrderService.confirm_receipt(db, order_id, user.id)
        push_to_user_sync(user.id, "order_status", {
            "orderId": order_id,
            "status": "completed",
            "message": "已确认收货，感谢您的购买！",
        })
        return ApiResponse(code=200, data=None)
    except ValueError as e:
        raise AppException(code=400, message=str(e))


# ─── 退款 ───

@router.post("/refunds", status_code=201)
def create_refund(
    data: RefundCreate,
    db=Depends(get_db),
    user=Depends(get_current_user),
):
    try:
        result = OrderService.create_refund(db, user.id, data)
        push_to_user_sync(user.id, "order_status", {
            "refundId": result.get("id") if isinstance(result, dict) else None,
            "orderId": data.orderId,
            "status": "refunding",
            "message": "退款申请已提交，请等待审核",
        })
        return ApiResponse(code=201, data=result)
    except ValueError as e:
        raise AppException(code=400, message=str(e))


@router.get("/refunds")
def list_refunds(db=Depends(get_db), user=Depends(get_current_user)):
    items = OrderService.list_refunds(db, user.id)
    return ApiResponse(code=200, data=items)


@router.get("/refunds/{refund_id}")
def get_refund(refund_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    from app.models.refund import Refund
    refund = db.query(Refund).filter(Refund.id == refund_id, Refund.user_id == user.id).first()
    if not refund:
        raise NotFoundException(message="退款单不存在")
    return ApiResponse(
        code=200,
        data={
            "id": refund.id,
            "refundNo": refund.refund_no,
            "orderId": refund.order_id,
            "orderItemId": refund.order_item_id,
            "reason": refund.reason,
            "description": refund.description,
            "refundAmount": float(refund.refund_amount),
            "status": refund.status,
            "rejectReason": refund.reject_reason,
            "createdAt": refund.created_at,
        },
    )
