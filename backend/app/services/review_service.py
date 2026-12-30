"""
智选商城 · 评价服务
"""

from sqlalchemy.orm import Session

from app.models.review import Review
from app.models.order import OrderItem, Order
from app.models.product import Product
from app.schemas.review import ReviewCreate, ReviewOut


class ReviewService:

    @staticmethod
    def create_review(db: Session, user_id: int, data: ReviewCreate) -> ReviewOut:
        """发表评价
        校验 order_item 属于当前用户且对应订单已完成/已收货。
        """
        order_item = (
            db.query(OrderItem)
            .join(Order, OrderItem.order_id == Order.id)
            .filter(
                OrderItem.id == data.orderItemId,
                Order.user_id == user_id,
                Order.status.in_(["delivered", "completed"]),
            )
            .first()
        )
        if not order_item:
            raise ValueError("订单商品不存在或不可评价")

        # 防止重复评价
        existing = db.query(Review).filter(
            Review.order_item_id == data.orderItemId,
            Review.user_id == user_id,
        ).first()
        if existing:
            raise ValueError("该商品已评价")

        product = db.query(Product).filter(Product.id == data.productId).first()
        if not product:
            raise ValueError("商品不存在")

        review = Review(
            user_id=user_id,
            product_id=data.productId,
            order_item_id=data.orderItemId,
            rating=data.rating,
            content=data.content,
            images=data.images or [],
        )
        db.add(review)
        db.flush()

        # 更新商品评分与评价数
        ReviewService._update_product_rating(db, product)

        db.commit()
        db.refresh(review)
        return ReviewOut.model_validate(review)

    @staticmethod
    def _update_product_rating(db: Session, product: Product):
        """重新计算商品平均评分和评价数"""
        from sqlalchemy import func
        result = db.query(
            func.avg(Review.rating).label("avg"),
            func.count(Review.id).label("cnt"),
        ).filter(Review.product_id == product.id).first()
        product.avg_rating = round(float(result.avg), 1) if result.avg else 0
        product.review_count = result.cnt or 0
