"""
智选商城 · 评价 API 路由
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models.user import User
from app.services.review_service import ReviewService
from app.schemas.review import ReviewCreate, ReviewOut
from app.schemas.common import ApiResponse
from app.middleware.error_handler import AppException

router = APIRouter(prefix="/reviews", tags=["评价"])


@router.post("", response_model=ApiResponse[ReviewOut], status_code=201)
def create_review(
    body: ReviewCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """🔒 发表商品评价"""
    try:
        review = ReviewService.create_review(db, current_user.id, body)
        return ApiResponse(code=201, message="评价成功", data=review)
    except ValueError as e:
        raise AppException(code=400, message=str(e))
