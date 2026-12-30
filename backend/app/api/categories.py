"""
智选商城 · 分类 API 路由
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.deps import get_db
from app.services.product_service import ProductService
from app.schemas.product import CategoryNode
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/categories", tags=["分类"])


@router.get("", response_model=ApiResponse[list[CategoryNode]])
def get_categories(db: Session = Depends(get_db)):
    """获取分类树"""
    tree = ProductService.get_category_tree(db)
    return ApiResponse(data=tree)
