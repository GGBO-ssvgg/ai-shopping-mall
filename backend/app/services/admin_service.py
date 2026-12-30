"""
智选商城 · 管理端服务
Dashboard 统计 / 商品管理 / 客户管理 / 订单管理 / 退款审批

字段映射（与 ORM 一致）：
  Product:    id / name / brand / category_id / is_on_sale(0/1) / sales_count
  ProductSku: id / product_id / sku_code / spec / current_price / original_price / stock_quantity / image
  Order:      id / order_no / user_id / status / total_amount / payment_amount / contact_name / paid_at / shipped_at
  Refund:     id / order_id / user_id / refund_amount / reason / status / reject_reason / approved_at / completed_at
"""
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.product import Product
from app.models.product_sku import ProductSku
from app.models.order import Order, OrderItem
from app.models.refund import Refund, Shipping
from app.middleware.error_handler import NotFoundException, ForbiddenException

logger = logging.getLogger(__name__)

STATUS_LABELS = {
    "pending": "待付款", "paid": "已支付", "shipped": "已发货",
    "delivered": "已签收", "completed": "已完成", "cancelled": "已取消",
}


class AdminService:

    # ==============================
    #  Dashboard
    # ==============================

    @staticmethod
    def get_dashboard(db: Session) -> dict:
        today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

        today_sales = db.query(func.coalesce(func.sum(Order.payment_amount), 0)).filter(
            Order.status.in_(["paid", "shipped", "delivered", "completed"]),
            Order.paid_at >= today_start,
        ).scalar() or 0

        today_orders = db.query(func.count(Order.id)).filter(
            Order.created_at >= today_start
        ).scalar() or 0

        new_users = db.query(func.count(User.id)).filter(
            User.created_at >= today_start
        ).scalar() or 0

        trend = []
        for i in range(6, -1, -1):
            day = today_start - timedelta(days=i)
            next_day = day + timedelta(days=1)
            amt = db.query(func.coalesce(func.sum(Order.payment_amount), 0)).filter(
                Order.status.in_(["paid", "shipped", "delivered", "completed"]),
                Order.paid_at >= day,
                Order.paid_at < next_day,
            ).scalar() or 0
            trend.append({"date": day.strftime("%m/%d"), "amount": float(amt)})

        status_dist = {}
        for s in STATUS_LABELS:
            cnt = db.query(func.count(Order.id)).filter(Order.status == s).scalar() or 0
            status_dist[s] = cnt

        top_rows = db.query(
            Product.id, Product.name,
            func.coalesce(func.sum(OrderItem.quantity), 0).label("sales")
        ).join(ProductSku, ProductSku.product_id == Product.id).join(
            OrderItem, OrderItem.sku_id == ProductSku.id
        ).join(Order, Order.id == OrderItem.order_id).filter(
            Order.status.in_(["paid", "shipped", "delivered", "completed"])
        ).group_by(Product.id, Product.name).order_by(
            func.sum(OrderItem.quantity).desc()
        ).limit(5).all()

        top_products = [{"id": r.id, "name": r.name, "sales": int(r.sales)} for r in top_rows]

        insight = ""
        if float(today_sales) > 0:
            yesterday_amt = db.query(func.coalesce(func.sum(Order.payment_amount), 0)).filter(
                Order.status.in_(["paid", "shipped", "delivered", "completed"]),
                Order.paid_at >= today_start - timedelta(days=1),
                Order.paid_at < today_start,
            ).scalar() or 1
            pct = round((float(today_sales) - float(yesterday_amt)) / float(yesterday_amt) * 100, 1)
            dir_word = "增长" if pct >= 0 else "下降"
            insight = f"今日成交额 ¥{float(today_sales):,.0f}，较昨日{dir_word} {abs(pct)}%。"

        return {
            "todaySales": float(today_sales), "todayOrders": today_orders,
            "newUsers": new_users, "pageViews": 0,
            "salesTrend": trend, "orderStatusDist": status_dist,
            "topProducts": top_products, "aiInsight": insight,
        }

    # ==============================
    #  商品管理
    # ==============================

    @staticmethod
    def list_products(db: Session, *, status=None, keyword=None,
                      page=1, page_size=20) -> dict:
        q = db.query(Product)

        if status == "on":
            q = q.filter(Product.is_on_sale == 1)
        elif status == "off":
            q = q.filter(Product.is_on_sale == 0)
        elif status == "warning":
            q = q.join(ProductSku).filter(
                ProductSku.stock_quantity <= ProductSku.warning_threshold
            ).distinct()

        if keyword:
            q = q.filter(Product.name.ilike(f"%{keyword}%"))

        total = q.count()
        products = q.order_by(Product.id.desc()).offset((page - 1) * page_size).limit(page_size).all()

        items = []
        for p in products:
            skus = db.query(ProductSku).filter(ProductSku.product_id == p.id).all()
            total_stock = sum(s.stock_quantity for s in skus)
            min_price = min((float(s.current_price) for s in skus), default=0)
            stock_status = "danger" if total_stock <= 5 else ("warning" if total_stock <= 20 else "ok")

            items.append({
                "id": p.id, "name": p.name, "categoryName": None,
                "price": min_price, "stock": total_stock,
                "sales": p.sales_count or 0,
                "isOnSale": p.is_on_sale == 1,
                "stockStatus": stock_status,
                "createdAt": p.created_at.isoformat() if p.created_at else None,
            })

        return {"items": items, "total": total, "page": page, "pageSize": page_size}

    @staticmethod
    def create_product(db: Session, data: dict) -> Product:
        p = Product(
            name=data["name"], category_id=data.get("categoryId"),
            description=data.get("description", ""), brand=data.get("brand", ""),
            main_image=data.get("mainImage", ""),
            is_on_sale=1, sales_count=0, avg_rating=0, review_count=0,
            created_at=datetime.now(timezone.utc), updated_at=datetime.now(timezone.utc),
        )
        db.add(p); db.commit(); db.refresh(p)
        return p

    @staticmethod
    def update_product(db: Session, pid: int, data: dict):
        p = db.query(Product).filter(Product.id == pid).first()
        if not p: raise NotFoundException("商品不存在")
        for k, v in data.items():
            if v is not None: setattr(p, k, v)
        p.updated_at = datetime.now(timezone.utc)
        db.commit()

    @staticmethod
    def toggle_product_status(db: Session, pid: int, on: bool):
        p = db.query(Product).filter(Product.id == pid).first()
        if not p: raise NotFoundException("商品不存在")
        p.is_on_sale = 1 if on else 0
        p.updated_at = datetime.now(timezone.utc)
        db.commit()

    @staticmethod
    def delete_product(db: Session, pid: int):
        p = db.query(Product).filter(Product.id == pid).first()
        if not p: raise NotFoundException("商品不存在")
        db.delete(p); db.commit()

    @staticmethod
    def create_sku(db: Session, pid: int, data: dict) -> ProductSku:
        s = ProductSku(
            product_id=pid, sku_code=data["skuCode"],
            spec={"name": data.get("name", "")},
            current_price=data["price"],
            original_price=data.get("costPrice", data["price"]),
            stock_quantity=data.get("stockQuantity", 0),
            image=data.get("imageUrl", ""),
            is_active=1,
        )
        db.add(s); db.commit(); db.refresh(s)
        return s

    @staticmethod
    def update_sku(db: Session, sid: int, data: dict):
        s = db.query(ProductSku).filter(ProductSku.id == sid).first()
        if not s: raise NotFoundException("SKU 不存在")
        field_map = {"price": "current_price", "costPrice": "original_price",
                     "stockQuantity": "stock_quantity", "imageUrl": "image"}
        for k, v in data.items():
            if v is not None:
                setattr(s, field_map.get(k, k), v)
        db.commit()

    # ==============================
    #  订单管理
    # ==============================

    @staticmethod
    def list_orders(db: Session, *, status=None, page=1, page_size=20):
        q = db.query(Order)
        if status:
            if status == "refunding":
                q = q.join(Refund, Refund.order_id == Order.id, isouter=True).filter(Refund.id != None)
            else:
                q = q.filter(Order.status == status)

        total = q.count()
        orders = q.order_by(Order.id.desc()).offset((page - 1) * page_size).limit(page_size).all()

        items = []
        for o in orders:
            first = db.query(OrderItem).filter(OrderItem.order_id == o.id).first()
            items.append({
                "id": o.id, "orderNo": o.order_no,
                "goods": first.product_name if first else "",
                "buyer": o.contact_name or "",
                "amount": f"¥{float(o.payment_amount or 0):.2f}",
                "status": o.status,
                "statusText": STATUS_LABELS.get(o.status, o.status),
                "paidAt": o.paid_at.isoformat() if o.paid_at else None,
                "createdAt": o.created_at.isoformat() if o.created_at else None,
            })
        return {"items": items, "total": total, "page": page, "pageSize": page_size}

    @staticmethod
    def ship_order(db: Session, oid: int, carrier: str, tracking_no: str):
        order = db.query(Order).filter(Order.id == oid).first()
        if not order: raise NotFoundException("订单不存在")
        if order.status != "paid": raise ForbiddenException("仅已支付订单可发货")
        order.status = "shipped"
        order.shipped_at = datetime.now(timezone.utc)
        db.add(Shipping(order_id=oid, carrier=carrier, tracking_no=tracking_no,
                        shipped_at=datetime.now(timezone.utc)))
        db.commit()

    # ==============================
    #  退款审批
    # ==============================

    @staticmethod
    def list_refunds(db: Session, *, status=None, page=1, page_size=20):
        q = db.query(Refund)
        if status: q = q.filter(Refund.status == status)
        total = q.count()
        refunds = q.order_by(Refund.id.desc()).offset((page - 1) * page_size).limit(page_size).all()

        items = []
        for r in refunds:
            order = db.query(Order).filter(Order.id == r.order_id).first()
            user = db.query(User).filter(User.id == r.user_id).first()
            items.append({
                "id": r.id, "orderId": r.order_id,
                "orderNo": order.order_no if order else None,
                "userId": r.user_id,
                "userName": (user.nickname or user.username) if user else None,
                "productName": r.reason or "",
                "refundAmount": float(r.refund_amount or 0),
                "reason": r.reason or "", "status": r.status,
                "createdAt": r.created_at.isoformat() if r.created_at else None,
            })
        return {"items": items, "total": total, "page": page, "pageSize": page_size}

    @staticmethod
    def approve_refund(db: Session, rid: int):
        r = db.query(Refund).filter(Refund.id == rid).first()
        if not r: raise NotFoundException("退款申请不存在")
        if r.status != "pending": raise ForbiddenException("仅待审核可操作")
        r.status = "approved"; r.approved_at = datetime.now(timezone.utc)
        order = db.query(Order).filter(Order.id == r.order_id).first()
        if order: order.status = "refunding"
        db.commit()

    @staticmethod
    def reject_refund(db: Session, rid: int, reason: str):
        r = db.query(Refund).filter(Refund.id == rid).first()
        if not r: raise NotFoundException("退款申请不存在")
        if r.status != "pending": raise ForbiddenException("仅待审核可操作")
        r.status = "rejected"; r.reject_reason = reason
        r.approved_at = datetime.now(timezone.utc)
        db.commit()

    @staticmethod
    def complete_refund(db: Session, rid: int):
        r = db.query(Refund).filter(Refund.id == rid).first()
        if not r: raise NotFoundException("退款申请不存在")
        r.status = "completed"; r.completed_at = datetime.now(timezone.utc)
        order = db.query(Order).filter(Order.id == r.order_id).first()
        if order: order.status = "cancelled"
        db.commit()

    # ==============================
    #  客户管理
    # ==============================

    @staticmethod
    def list_customers(db: Session, *, keyword=None, page=1, page_size=20):
        q = db.query(User).filter(User.role == "buyer")
        if keyword:
            q = q.filter(User.username.ilike(f"%{keyword}%") | User.nickname.ilike(f"%{keyword}%"))
        total = q.count()
        users = q.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size).all()

        items = []
        for u in users:
            cnt = db.query(func.count(Order.id)).filter(Order.user_id == u.id).scalar() or 0
            spent = db.query(func.coalesce(func.sum(Order.payment_amount), 0)).filter(
                Order.user_id == u.id,
                Order.status.in_(["paid", "shipped", "delivered", "completed"]),
            ).scalar() or 0
            last = db.query(Order).filter(Order.user_id == u.id).order_by(Order.id.desc()).first()

            items.append({
                "id": u.id, "username": u.username, "nickname": u.nickname,
                "avatar": u.avatar, "role": u.role,
                "totalOrders": cnt, "totalSpent": float(spent),
                "lastOrderAt": last.created_at.isoformat() if last else None,
                "createdAt": u.created_at.isoformat() if u.created_at else None,
            })
        return {"items": items, "total": total, "page": page, "pageSize": page_size}

    @staticmethod
    def get_customer_detail(db: Session, uid: int):
        u = db.query(User).filter(User.id == uid, User.role == "buyer").first()
        if not u: raise NotFoundException("用户不存在")
        cnt = db.query(func.count(Order.id)).filter(Order.user_id == uid).scalar() or 0
        spent = db.query(func.coalesce(func.sum(Order.payment_amount), 0)).filter(
            Order.user_id == uid,
            Order.status.in_(["paid", "shipped", "delivered", "completed"]),
        ).scalar() or 0
        return {
            "id": u.id, "username": u.username, "nickname": u.nickname,
            "avatar": u.avatar, "email": u.email, "phone": u.phone,
            "role": u.role, "totalOrders": cnt, "totalSpent": float(spent),
            "aiPortrait": None,
        }
