"""
购物车 API 路由
"""

from fastapi import APIRouter, Depends

from app.deps import get_db, get_current_user
from app.schemas.cart import CartItemCreate, CartItemUpdate
from app.schemas.common import ApiResponse
from app.services.cart_service import CartService
from app.middleware.error_handler import AppException, NotFoundException

router = APIRouter(prefix="/cart", tags=["购物车"])


@router.get("")
def list_cart(db=Depends(get_db), user=Depends(get_current_user)):
    items = CartService.list_cart(db, user.id)
    return ApiResponse(code=200, data=items)


@router.post("", status_code=201)
def add_to_cart(data: CartItemCreate, db=Depends(get_db), user=Depends(get_current_user)):
    try:
        result = CartService.add_item(db, user.id, data)
        return ApiResponse(code=201, data=result)
    except Exception as e:
        raise AppException(code=400, message=str(e))


@router.put("/{cart_id}")
def update_cart_quantity(
    cart_id: int,
    data: CartItemUpdate,
    db=Depends(get_db),
    user=Depends(get_current_user),
):
    ok = CartService.update_quantity(db, user.id, cart_id, data)
    if not ok:
        raise NotFoundException(message="购物车项不存在")
    return ApiResponse(code=200, data=None)


@router.delete("/{cart_id}")
def remove_cart_item(cart_id: int, db=Depends(get_db), user=Depends(get_current_user)):
    ok = CartService.remove_item(db, user.id, cart_id)
    if not ok:
        raise NotFoundException(message="购物车项不存在")
    return ApiResponse(code=200, data=None)


@router.delete("")
def clear_cart(db=Depends(get_db), user=Depends(get_current_user)):
    CartService.clear_cart(db, user.id)
    return ApiResponse(code=200, data=None)


@router.post("/check")
def check_cart(
    body: dict,
    db=Depends(get_db),
    user=Depends(get_current_user),
):
    """结算前校验，检查下架/库存"""
    cart_ids = body.get("cartItemIds", [])
    if not cart_ids:
        raise AppException(code=400, message="请选择商品")
    problems = CartService.check_items(db, user.id, cart_ids)
    return ApiResponse(
        code=200,
        data={
            "canCheckout": len(problems) == 0,
            "problems": problems,
        },
    )
