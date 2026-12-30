"""
智选商城 · 商品 API 路由
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.deps import get_db
from app.services.product_service import ProductService
from app.schemas.product import ProductFilterParams, ProductBrief, ProductDetail, CategoryNode, ReviewBrief
from app.schemas.common import ApiResponse, ApiListResponse, ListData

router = APIRouter(prefix="/products", tags=["商品"])


# ----------------------------------------------------------------
# 商品列表
# ----------------------------------------------------------------

@router.get("", response_model=ApiListResponse[ProductBrief])
def list_products(
    keyword: str = Query(default=None, description="搜索关键词"),
    categoryId: int = Query(default=None, description="分类ID"),
    sortBy: str = Query(default=None, description="排序: price_asc|price_desc|sales|rating|newest"),
    minPrice: float = Query(default=None, description="最低价筛选"),
    maxPrice: float = Query(default=None, description="最高价筛选"),
    brand: str = Query(default=None, description="品牌筛选"),
    pageNum: int = Query(default=1, ge=1),
    pageSize: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """商品列表：支持搜索、分类、价格区间、排序、分页"""
    params = ProductFilterParams(
        keyword=keyword,
        categoryId=categoryId,
        sortBy=sortBy,
        minPrice=minPrice,
        maxPrice=maxPrice,
        brand=brand,
        pageNum=pageNum,
        pageSize=pageSize,
    )
    result = ProductService.list_products(db, params)
    return ApiListResponse(data=result)


# ----------------------------------------------------------------
# 商品详情
# ----------------------------------------------------------------

@router.get("/{product_id}", response_model=ApiResponse[ProductDetail])
def get_product(product_id: int, db: Session = Depends(get_db)):
    """商品详情：含 SKU 列表、分类、AI 评价总结"""
    detail = ProductService.get_product_detail(db, product_id)
    if not detail:
        return ApiResponse(code=404, message="商品不存在")
    return ApiResponse(data=detail)


# ----------------------------------------------------------------
# 商品评价
# ----------------------------------------------------------------

@router.get("/{product_id}/reviews", response_model=ApiListResponse[ReviewBrief])
def get_product_reviews(
    product_id: int,
    pageNum: int = Query(default=1, ge=1),
    pageSize: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """商品评价列表"""
    result = ProductService.get_product_reviews(db, product_id, pageNum, pageSize)
    return ApiListResponse(data=result)
