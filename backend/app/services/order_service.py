"""
订单服务
- 创建订单（悲观锁扣库存 → 清购物车 → 写订单+快照 → 15分钟支付Redis倒计时）
- 列表 / 详情
- 模拟支付 / 取消 / 确认收货
- 退款申请
"""

from datetime import datetime, timedelta
from typing import List, Optional
import logging

from sqlalchemy.orm import Session
from sqlalchemy import select, and_

from config import get_settings
from app.models.cart import CartItem
from app.models.order import Order, OrderItem
from app.models.product_sku import ProductSku
from app.models.product import Product
from app.models.address import Address
from app.models.refund import Refund, Shipping
from app.schemas.order import (
    OrderCreate, OrderCreateOut, OrderPay, RefundCreate,
    OrderDetailOut, OrderBriefOut, RefundOut,
)

logger = logging.getLogger(__name__)
settings = get_settings()


def _get_redis_client():
    """获取 Redis 客户端（降级：未安装 redis-py 或连接失败返回 None）。"""
    try:
        import redis
        return redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD or None,
            db=settings.REDIS_DB,
            decode_responses=True,
            socket_connect_timeout=2,
        )
    except Exception:
        return None


def _generate_order_no(db: Session) -> str:
    """生成订单号 ZM+日期+4位序列
    注意：基于 COUNT 生成序列号存在并发风险（两个同时创建可能拿到相同编号）。
    生产环境建议用数据库 AUTO_INCREMENT 或 Redis INCR 代替。"""
    today = datetime.now().strftime("%Y%m%d")
    count = (
        db.query(Order)
        .filter(Order.order_no.like(f"ZM{today}%"))
        .count()
    )
    return f"ZM{today}{count + 1:04d}"


def _generate_refund_no(db: Session) -> str:
    """生成退款单号 RF+日期+4位序列"""
    today = datetime.now().strftime("%Y%m%d")
    count = (
        db.query(Refund)
        .filter(Refund.refund_no.like(f"RF{today}%"))
        .count()
    )
    return f"RF{today}{count + 1:04d}"


class OrderService:

    @staticmethod
    def create_order(db: Session, user_id: int, data: OrderCreate) -> OrderCreateOut:
        """
        从购物车选中项创建订单：
        1. 悲观锁查 SKU 库存
        2. 校验库存
        3. 扣库存
        4. 删除对应购物车项
        5. 写订单 + 订单商品快照
        6. 写 Redis 倒计时（若 Redis 可用）
        """
        # 1. 悲观锁查 SKU
        cart_rows = (
            db.query(CartItem, ProductSku, Product)
            .join(ProductSku, CartItem.sku_id == ProductSku.id)
            .join(Product, ProductSku.product_id == Product.id)
            .filter(
                CartItem.user_id == user_id,
                CartItem.id.in_(data.cartItemIds),
            )
            .with_for_update(of=ProductSku)  # 悲观锁
            .all()
        )

        if not cart_rows:
            raise ValueError("购物车中没有选中商品")

        # 2. 校验库存并计算金额
        total_amount = 0.0
        order_items_data = []
        for cart_item, sku, product in cart_rows:
            if sku.is_active != 1 or product.is_on_sale != 1:
                raise ValueError(f"「{product.name}」已下架")
            if sku.stock_quantity is not None and cart_item.quantity > sku.stock_quantity:
                raise ValueError(
                    f"「{product.name}」库存不足（需 {cart_item.quantity}，剩 {sku.stock_quantity}）"
                )
            price = float(sku.current_price)
            subtotal = price * cart_item.quantity
            total_amount += subtotal
            order_items_data.append({
                "sku": sku,
                "product": product,
                "cart_item": cart_item,
                "unit_price": price,
                "quantity": cart_item.quantity,
                "subtotal": subtotal,
            })

        total_amount = round(total_amount, 2)
        discount_amount = 0.0
        payment_amount = total_amount

        # 3. 扣库存
        for oid in order_items_data:
            sku = oid["sku"]
            if sku.stock_quantity is not None:
                sku.stock_quantity -= oid["quantity"]

        # 4. 删除对应购物车项
        cart_ids_to_remove = [o["cart_item"].id for o in order_items_data]
        db.query(CartItem).filter(CartItem.id.in_(cart_ids_to_remove)).delete(
            synchronize_session=False
        )

        # 5. 写订单（若传入 addressId 则使用真实地址，否则兜底）
        expire_at = datetime.now() + timedelta(minutes=settings.ORDER_EXPIRE_MINUTES)

        # 优先使用传入 addressId，否则取默认地址
        address = None
        if data.addressId:
            address = db.query(Address).filter(
                Address.id == data.addressId,
                Address.user_id == user_id,
            ).first()
            if not address:
                raise ValueError("收货地址不存在")
        else:
            address = db.query(Address).filter(
                Address.user_id == user_id,
                Address.is_default == 1,
            ).first()
            if not address:
                raise ValueError("未选择收货地址且没有默认地址")

        shipping_address = {
            "receiver": address.receiver_name,
            "phone": address.phone,
            "province": address.province,
            "city": address.city,
            "district": address.district,
            "detail": address.detail,
        }
        contact_phone = address.phone
        contact_name = address.receiver_name

        order = Order(
            order_no=_generate_order_no(db),
            user_id=user_id,
            status="pending",
            total_amount=total_amount,
            discount_amount=discount_amount,
            payment_amount=payment_amount,
            shipping_address=shipping_address,
            contact_phone=contact_phone,
            contact_name=contact_name,
            remark=data.remark,
            expire_at=expire_at,
        )
        db.add(order)
        db.flush()  # 获取 order.id

        # 写订单商品快照
        for oid in order_items_data:
            db.add(OrderItem(
                order_id=order.id,
                sku_id=oid["sku"].id,
                product_name=oid["product"].name,
                sku_spec=oid["sku"].spec or {},
                unit_price=oid["unit_price"],
                quantity=oid["quantity"],
                subtotal=oid["subtotal"],
                product_image=oid["sku"].image or oid["product"].main_image,
            ))

        db.commit()

        # 6. Redis 支付倒计时（降级：无 Redis 不报错）
        r = _get_redis_client()
        if r:
            try:
                key = f"order:expire:{order.id}"
                ttl = settings.ORDER_EXPIRE_MINUTES * 60
                r.setex(key, ttl, "pending")
                r.close()
            except Exception:
                logger.warning("Redis 不可用，跳过支付倒计时")
        else:
            logger.warning("Redis 不可用，跳过支付倒计时")

        return OrderCreateOut(
            orderId=order.id,
            orderNo=order.order_no,
            paymentAmount=payment_amount,
            expireAt=expire_at,
        )

    @staticmethod
    def list_orders(
        db: Session,
        user_id: int,
        status: Optional[str] = None,
        page_num: int = 1,
        page_size: int = 10,
    ) -> tuple:
        """订单列表"""
        q = db.query(Order).filter(Order.user_id == user_id)
        if status:
            q = q.filter(Order.status == status)
        total = q.count()
        orders = (
            q.order_by(Order.created_at.desc())
            .offset((page_num - 1) * page_size)
            .limit(page_size)
            .all()
        )

        result = []
        for o in orders:
            items = db.query(OrderItem).filter(OrderItem.order_id == o.id).all()
            result.append({
                "id": o.id,
                "orderNo": o.order_no,
                "status": o.status,
                "totalAmount": float(o.total_amount),
                "paymentAmount": float(o.payment_amount),
                "contactName": o.contact_name,
                "items": [
                    {
                        "id": i.id,
                        "skuId": i.sku_id,
                        "productName": i.product_name,
                        "skuSpec": i.sku_spec or {},
                        "unitPrice": float(i.unit_price),
                        "quantity": i.quantity,
                        "subtotal": float(i.subtotal),
                        "productImage": i.product_image,
                    }
                    for i in items
                ],
                "createdAt": o.created_at,
            })
        return result, total

    @staticmethod
    def get_order_detail(db: Session, order_id: int, user_id: int) -> dict:
        """订单详情"""
        order = (
            db.query(Order)
            .filter(Order.id == order_id, Order.user_id == user_id)
            .first()
        )
        if not order:
            raise ValueError("订单不存在")

        items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
        shipping = db.query(Shipping).filter(Shipping.order_id == order.id).first()

        return {
            "id": order.id,
            "orderNo": order.order_no,
            "status": order.status,
            "totalAmount": float(order.total_amount),
            "discountAmount": float(order.discount_amount),
            "paymentAmount": float(order.payment_amount),
            "paymentMethod": order.payment_method,
            "shippingAddress": order.shipping_address or {},
            "contactPhone": order.contact_phone,
            "contactName": order.contact_name,
            "remark": order.remark,
            "paidAt": order.paid_at,
            "shippedAt": order.shipped_at,
            "deliveredAt": order.delivered_at,
            "cancelledAt": order.cancelled_at,
            "expireAt": order.expire_at,
            "createdAt": order.created_at,
            "items": [
                {
                    "id": i.id,
                    "skuId": i.sku_id,
                    "productName": i.product_name,
                    "skuSpec": i.sku_spec or {},
                    "unitPrice": float(i.unit_price),
                    "quantity": i.quantity,
                    "subtotal": float(i.subtotal),
                    "productImage": i.product_image,
                }
                for i in items
            ],
            "shipping": {
                "carrier": shipping.carrier,
                "trackingNo": shipping.tracking_no,
                "shippedAt": shipping.shipped_at.isoformat() if shipping and shipping.shipped_at else None,
            } if shipping else None,
        }

    @staticmethod
    def pay_order(db: Session, order_id: int, user_id: int, data: OrderPay):
        """模拟支付"""
        order = (
            db.query(Order)
            .filter(Order.id == order_id, Order.user_id == user_id)
            .first()
        )
        if not order:
            raise ValueError("订单不存在")
        if order.status != "pending":
            raise ValueError("订单状态不可支付")
        if order.expire_at and datetime.now() > order.expire_at:
            raise ValueError("订单已过期，请重新下单")

        order.status = "paid"
        order.payment_method = data.paymentMethod
        order.paid_at = datetime.now()

        # 清理 Redis 倒计时（降级：无 Redis 不报错）
        r = _get_redis_client()
        if r:
            try:
                r.delete(f"order:expire:{order_id}")
                r.close()
            except Exception:
                pass

        db.commit()

    @staticmethod
    def cancel_order(db: Session, order_id: int, user_id: int):
        """取消订单（仅 pending）"""
        order = (
            db.query(Order)
            .filter(Order.id == order_id, Order.user_id == user_id)
            .first()
        )
        if not order:
            raise ValueError("订单不存在")
        if order.status != "pending":
            raise ValueError("只能取消待支付订单")

        # 恢复库存
        items = db.query(OrderItem).filter(OrderItem.order_id == order_id).all()
        for item in items:
            sku = db.query(ProductSku).filter(ProductSku.id == item.sku_id).first()
            if sku and sku.stock_quantity is not None:
                sku.stock_quantity += item.quantity

        order.status = "cancelled"
        order.cancelled_at = datetime.now()

        # 清理 Redis（降级：无 Redis 不报错）
        r = _get_redis_client()
        if r:
            try:
                r.delete(f"order:expire:{order_id}")
                r.close()
            except Exception:
                pass

        db.commit()

    @staticmethod
    def confirm_receipt(db: Session, order_id: int, user_id: int):
        """确认收货"""
        order = (
            db.query(Order)
            .filter(Order.id == order_id, Order.user_id == user_id)
            .first()
        )
        if not order:
            raise ValueError("订单不存在")
        if order.status != "shipped":
            raise ValueError("只能确认已发货的订单")
        order.status = "delivered"
        order.delivered_at = datetime.now()
        db.commit()

    # ─── 退款 ───

    @staticmethod
    def create_refund(db: Session, user_id: int, data: RefundCreate) -> dict:
        """申请退款"""
        order = db.query(Order).filter(Order.id == data.orderId, Order.user_id == user_id).first()
        if not order:
            raise ValueError("订单不存在")
        if order.status not in ("paid", "shipped", "delivered"):
            raise ValueError("当前订单状态不可退款")

        order_item = db.query(OrderItem).filter(
            OrderItem.id == data.orderItemId,
            OrderItem.order_id == data.orderId,
        ).first()
        if not order_item:
            raise ValueError("订单商品不存在")

        refund = Refund(
            refund_no=_generate_refund_no(db),
            order_id=data.orderId,
            order_item_id=data.orderItemId,
            user_id=user_id,
            reason=data.reason,
            description=data.description,
            refund_amount=data.refundAmount,
            status="pending",
        )
        db.add(refund)
        db.commit()
        db.refresh(refund)
        return {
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
        }

    @staticmethod
    def list_refunds(db: Session, user_id: int):
        """我的退款列表"""
        refunds = (
            db.query(Refund)
            .filter(Refund.user_id == user_id)
            .order_by(Refund.created_at.desc())
            .all()
        )
        return [
            {
                "id": r.id,
                "refundNo": r.refund_no,
                "orderId": r.order_id,
                "orderItemId": r.order_item_id,
                "reason": r.reason,
                "description": r.description,
                "refundAmount": float(r.refund_amount),
                "status": r.status,
                "rejectReason": r.reject_reason,
                "createdAt": r.created_at,
            }
            for r in refunds
        ]
