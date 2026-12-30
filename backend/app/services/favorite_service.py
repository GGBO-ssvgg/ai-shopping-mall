"""
智选商城 · 收藏服务
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.favorite import Favorite
from app.models.product import Product
from app.schemas.favorite import FavoriteCreate, FavoriteOut
from app.middleware.error_handler import ConflictException


class FavoriteService:

    @staticmethod
    def list_favorites(db: Session, user_id: int, page_num: int = 1, page_size: int = 20):
        """我的收藏列表（含商品简要信息）"""
        query = (
            db.query(Favorite, Product)
            .join(Product, Favorite.product_id == Product.id)
            .filter(Favorite.user_id == user_id)
            .order_by(Favorite.created_at.desc())
        )
        total = query.count()
        rows = query.offset((page_num - 1) * page_size).limit(page_size).all()

        items = []
        for fav, product in rows:
            # 计算价格区间（若 SKU 足够多时这里应走子查询，收藏列表量级小，直接查即可）
            skus = product.skus if hasattr(product, "skus") else []
            prices = [float(s.current_price) for s in skus if s.is_active == 1]
            items.append({
                "id": fav.id,
                "product_id": product.id,
                "name": product.name,
                "brand": product.brand,
                "main_image": product.main_image,
                "min_price": min(prices) if prices else None,
                "max_price": max(prices) if prices else None,
                "avg_rating": float(product.avg_rating) if product.avg_rating else 0,
                "created_at": fav.created_at,
            })

        return {
            "items": [FavoriteOut.model_validate(i) for i in items],
            "total": total,
            "page": page_num,
            "pageSize": page_size,
        }

    @staticmethod
    def create_favorite(db: Session, user_id: int, data: FavoriteCreate) -> FavoriteOut:
        """收藏商品"""
        existing = db.query(Favorite).filter(
            and_(Favorite.user_id == user_id, Favorite.product_id == data.productId)
        ).first()
        if existing:
            raise ConflictException(message="已收藏该商品")

        product = db.query(Product).filter(Product.id == data.productId).first()
        if not product:
            raise ValueError("商品不存在")

        fav = Favorite(user_id=user_id, product_id=data.productId)
        db.add(fav)
        db.commit()
        db.refresh(fav)

        skus = product.skus if hasattr(product, "skus") else []
        prices = [float(s.current_price) for s in skus if s.is_active == 1]
        return FavoriteOut.model_validate({
            "id": fav.id,
            "product_id": product.id,
            "name": product.name,
            "brand": product.brand,
            "main_image": product.main_image,
            "min_price": min(prices) if prices else None,
            "max_price": max(prices) if prices else None,
            "avg_rating": float(product.avg_rating) if product.avg_rating else 0,
            "created_at": fav.created_at,
        })

    @staticmethod
    def delete_favorite(db: Session, user_id: int, product_id: int):
        """取消收藏（按 product_id 删除）"""
        fav = db.query(Favorite).filter(
            and_(Favorite.user_id == user_id, Favorite.product_id == product_id)
        ).first()
        if not fav:
            raise ValueError("收藏记录不存在")
        db.delete(fav)
        db.commit()
