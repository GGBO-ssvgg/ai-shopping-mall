"""
购物车服务
- 加购（重复 SKU 合并数量）
- 列表（LEFT JOIN 获取产品/规格实时信息 + 校验）
- 改数量 / 删除 / 清空
- 结算前校验
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.cart import CartItem
from app.models.product_sku import ProductSku
from app.models.product import Product
from app.schemas.cart import CartItemCreate, CartItemUpdate, CartItemOut, CartCheckResult


class CartService:

    @staticmethod
    def list_cart(db: Session, user_id: int) -> List[dict]:
        """购物车列表，含实时校验"""
        rows = (
            db.query(
                CartItem.id,
                CartItem.sku_id,
                CartItem.quantity,
                CartItem.created_at,
                ProductSku.product_id,
                ProductSku.spec,
                ProductSku.current_price,
                ProductSku.original_price,
                ProductSku.stock_quantity,
                ProductSku.image,
                ProductSku.is_active,
                Product.name.label("product_name"),
                Product.is_on_sale.label("product_status"),
            )
            .select_from(CartItem)
            .join(ProductSku, CartItem.sku_id == ProductSku.id)
            .join(Product, ProductSku.product_id == Product.id)
            .filter(CartItem.user_id == user_id)
            .order_by(CartItem.created_at.desc())
            .all()
        )

        result = []
        for r in rows:
            can_checkout = True
            warning = None

            # 产品已下架
            if r.product_status != 1:
                can_checkout = False
                warning = "已下架"
            # SKU 已下架
            elif r.is_active != 1:
                can_checkout = False
                warning = "已下架"
            # 库存不足
            elif r.stock_quantity is not None and r.quantity > r.stock_quantity:
                can_checkout = False
                warning = "库存不足"

            # 价格变动提示
            if r.original_price and r.current_price < r.original_price and can_checkout:
                discount = float(r.original_price) - float(r.current_price)
                warning = f"已降价 ¥{discount:.2f}"

            result.append({
                "id": r.id,
                "skuId": r.sku_id,
                "productId": r.product_id,
                "productName": r.product_name,
                "skuSpec": r.spec or {},
                "currentPrice": float(r.current_price) if r.current_price else 0,
                "originalPrice": float(r.original_price) if r.original_price else None,
                "productImage": r.image,
                "quantity": r.quantity,
                "stockQuantity": r.stock_quantity or 0,
                "canCheckout": can_checkout,
                "warning": warning,
                "createdAt": r.created_at,
            })
        return result

    @staticmethod
    def add_item(db: Session, user_id: int, data: CartItemCreate) -> dict:
        """加入购物车，重复 SKU 合并数量"""
        existing = (
            db.query(CartItem)
            .filter(CartItem.user_id == user_id, CartItem.sku_id == data.skuId)
            .first()
        )
        if existing:
            existing.quantity += data.quantity
            db.commit()
            db.refresh(existing)
            return {"id": existing.id, "quantity": existing.quantity, "added": False}
        item = CartItem(user_id=user_id, sku_id=data.skuId, quantity=data.quantity)
        db.add(item)
        db.commit()
        db.refresh(item)
        return {"id": item.id, "quantity": item.quantity, "added": True}

    @staticmethod
    def update_quantity(db: Session, user_id: int, cart_id: int, data: CartItemUpdate) -> bool:
        item = db.query(CartItem).filter(
            CartItem.id == cart_id, CartItem.user_id == user_id
        ).first()
        if not item:
            return False
        item.quantity = data.quantity
        db.commit()
        return True

    @staticmethod
    def remove_item(db: Session, user_id: int, cart_id: int) -> bool:
        item = db.query(CartItem).filter(
            CartItem.id == cart_id, CartItem.user_id == user_id
        ).first()
        if not item:
            return False
        db.delete(item)
        db.commit()
        return True

    @staticmethod
    def clear_cart(db: Session, user_id: int):
        db.query(CartItem).filter(CartItem.user_id == user_id).delete()
        db.commit()

    @staticmethod
    def check_items(db: Session, user_id: int, cart_ids: List[int]) -> list:
        """校验指定购物车项是否可结算"""
        items = (
            db.query(CartItem)
            .filter(CartItem.user_id == user_id, CartItem.id.in_(cart_ids))
            .all()
        )
        problems = []
        for item in items:
            sku = db.query(ProductSku).filter(ProductSku.id == item.sku_id).first()
            if not sku or sku.is_active != 1:
                problems.append({
                    "cartId": item.id,
                    "skuId": item.sku_id,
                    "reason": "已下架",
                })
            elif sku.stock_quantity is not None and item.quantity > sku.stock_quantity:
                problems.append({
                    "cartId": item.id,
                    "skuId": item.sku_id,
                    "reason": f"库存不足（仅剩{sku.stock_quantity}件）",
                })
        return problems
