"""
智选商城 · 收藏 API 路由
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models.user import User
from app.services.favorite_service import FavoriteService
from app.schemas.favorite import FavoriteCreate, FavoriteOut
from app.schemas.common import ApiResponse, ApiListResponse
from app.middleware.error_handler import AppException

router = APIRouter(prefix="/favorites", tags=["收藏"])


@router.get("", response_model=ApiListResponse[FavoriteOut])
def list_favorites(
    pageNum: int = 1,
    pageSize: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """🔒 我的收藏列表"""
    result = FavoriteService.list_favorites(db, current_user.id, pageNum, pageSize)
    return ApiListResponse(data=result)


@router.post("", response_model=ApiResponse[FavoriteOut], status_code=201)
def create_favorite(
    body: FavoriteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """🔒 收藏商品"""
    try:
        fav = FavoriteService.create_favorite(db, current_user.id, body)
        return ApiResponse(code=201, message="收藏成功", data=fav)
    except ValueError as e:
        raise AppException(code=400, message=str(e))


@router.delete("/{product_id}")
def delete_favorite(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """🔒 取消收藏（按商品ID）"""
    try:
        FavoriteService.delete_favorite(db, current_user.id, product_id)
        return ApiResponse(code=200, message="已取消收藏")
    except ValueError as e:
        raise AppException(code=404, message=str(e))
