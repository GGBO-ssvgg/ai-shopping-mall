"""
智选商城 · 用户地址 API 路由
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models.user import User
from app.services.user_service import UserService
from app.schemas.address import AddressCreate, AddressUpdate, AddressOut
from app.schemas.common import ApiResponse, ApiListResponse, ListData
from app.middleware.error_handler import AppException

router = APIRouter(prefix="/user", tags=["用户"])


@router.get("/addresses", response_model=ApiListResponse[AddressOut])
def list_addresses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """🔒 获取当前用户地址列表"""
    items = UserService.list_addresses(db, current_user.id)
    return ApiListResponse(
        data=ListData(items=items, total=len(items), page=1, pageSize=len(items))
    )


@router.post("/addresses", response_model=ApiResponse[AddressOut], status_code=201)
def create_address(
    body: AddressCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """🔒 新增收货地址"""
    try:
        addr = UserService.create_address(db, current_user.id, body)
        return ApiResponse(code=201, message="新增地址成功", data=addr)
    except ValueError as e:
        raise AppException(code=400, message=str(e))


@router.put("/addresses/{address_id}", response_model=ApiResponse[AddressOut])
def update_address(
    address_id: int,
    body: AddressUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """🔒 编辑收货地址"""
    try:
        addr = UserService.update_address(db, current_user.id, address_id, body)
        return ApiResponse(code=200, message="地址更新成功", data=addr)
    except ValueError as e:
        raise AppException(code=404, message=str(e))


@router.delete("/addresses/{address_id}")
def delete_address(
    address_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """🔒 删除收货地址"""
    try:
        UserService.delete_address(db, current_user.id, address_id)
        return ApiResponse(code=200, message="删除成功")
    except ValueError as e:
        raise AppException(code=404, message=str(e))


@router.put("/addresses/{address_id}/default", response_model=ApiResponse[AddressOut])
def set_default_address(
    address_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """🔒 设为默认地址"""
    try:
        addr = UserService.set_default_address(db, current_user.id, address_id)
        return ApiResponse(code=200, message="默认地址设置成功", data=addr)
    except ValueError as e:
        raise AppException(code=404, message=str(e))
