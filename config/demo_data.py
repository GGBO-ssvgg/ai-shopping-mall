"""
智选商城 — 演示数据插入脚本
向 zx_mall 数据库插入评价、购物车、订单、物流、退款等演示数据
运行方式: cd backend && .venv/Scripts/python.exe ../config/demo_data.py
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from datetime import datetime, timedelta
from database import SessionLocal
from app.models.user import User
from app.models.product import Product
from app.models.product_sku import ProductSku
from app.models.review import Review
from app.models.cart import CartItem
from app.models.order import Order, OrderItem
from app.models.refund import Shipping, Refund

db = SessionLocal()

# ============================================================
# 0. 清理旧数据（保留基础数据：users/categories/products/skus）
# ============================================================
print("清理旧演示数据...")
db.execute(Review.__table__.delete())
db.execute(CartItem.__table__.delete())
db.execute(Shipping.__table__.delete())
db.execute(Refund.__table__.delete())
db.execute(OrderItem.__table__.delete())
db.execute(Order.__table__.delete())

# 重置商品评价计数
for p in db.query(Product).all():
    p.review_count = 0
    p.avg_rating = 0.0
    p.sales_count = 0
db.flush()

# ============================================================
# 1. 评价数据 (Reviews)
# ============================================================
print("插入评价数据...")

review_data = [
    # 华为 Mate 70 Pro (产品1)
    (3, 1, None, 5, "拍照效果惊艳，XMAGE影像系统名不虚传。夜景模式尤其出色，信号也比之前的手机好太多了。续航一天半没问题。", '["https://picsum.photos/seed/r1a/400/400","https://picsum.photos/seed/r1b/400/400"]'),
    (3, 1, None, 4, "手机整体很好，就是有点重。麒麟芯片回归真的很提气，鸿蒙系统也很流畅。送的保护壳质感不错。", '[]'),
    (3, 1, None, 5, "给老婆买的，她特别喜欢。拍照效果比苹果好，颜色很正。发货也很快，隔天就到了。", '["https://picsum.photos/seed/r1c/400/400"]'),
    # AirPods Pro 3 (产品2)
    (3, 2, None, 5, "降噪效果比二代又提升了，通透模式更加自然。自适应音频真的很好用，戴着跑步也不会掉。", '[]'),
    (3, 2, None, 4, "音质不错，连接稳定。但是续航感觉没有宣传的那么长，大概能用4-5小时就需要充电。", '[]'),
    (5, 2, None, 5, "性价比很高！对比了几个品牌的降噪耳机，还是苹果的体验最好。和iPhone无缝连接太方便了。", '[]'),
    # MacBook Air M4 (产品3)
    (3, 3, None, 5, "M4芯片真的强，同时开20个Chrome标签页+PS+VS Code一点都不卡。续航能撑一整天，再也不用带充电器了。", '["https://picsum.photos/seed/r3a/400/400"]'),
    (5, 3, None, 5, "轻薄便携，性能超越我的预期。午夜色很好看但容易沾指纹，建议买银色。总体非常满意。", '[]'),
    # ZARA 连衣裙 (产品4)
    (3, 4, None, 3, "款式好看但面料一般，洗了一次有点缩水。不过这个价格也算对得起了，适合穿一季。", '[]'),
    (5, 4, None, 5, "超好看！拍照很上镜，穿去海边旅游回头率很高。M码我155/48kg刚好。", '["https://picsum.photos/seed/r4a/400/400"]'),
    (3, 4, None, 4, "颜色比图片深一点，但也可以接受。物流很快，包装精美。建议买大一码。", '[]'),
    # 兰蔻小黑瓶 (产品5)
    (3, 5, None, 5, "用了两周，皮肤真的变细腻了。精华质地清爽不粘腻，吸收很快。会回购！", '["https://picsum.photos/seed/r5a/400/400"]'),
    (5, 5, None, 4, "正品，和专柜一样。但滴管设计取用不太方便，希望能改进包装。效果还是很好的。", '[]'),
    # 三只松鼠坚果 (产品6)
    (3, 6, None, 5, "分量很足，包装精美送礼也很体面。坚果新鲜脆香，最喜欢夏威夷果和腰果。已回购三次了。", '[]'),
    (5, 6, None, 5, "物流超快第二天就到了。大礼包很适合过年囤货，独立小包装方便携带。推荐！", '[]'),
    (3, 6, None, 4, "整体不错，但核桃有点少，夏威夷果比较多。价格实惠，性价比高。", '[]'),
    # 苏泊尔不粘锅 (产品7)
    (3, 7, None, 5, "真的不粘！煎鸡蛋不放油都可以。三件套很实用，炒锅+煎锅+汤锅齐全了。涂层看起来也很耐用。", '["https://picsum.photos/seed/r7a/400/400"]'),
    (5, 7, None, 4, "锅具质量不错，就是有点重。手柄防烫设计很好。配送包装严实没有磕碰。", '[]'),
    # Nike Air Max 270 (产品8)
    (3, 8, None, 5, "踩屎感十足！气垫回弹很好，跑步走路都舒服。黑白配色百搭，配什么裤子都好看。", '["https://picsum.photos/seed/r8a/400/400"]'),
    (5, 8, None, 4, "尺码偏小，建议买大半码。鞋底耐磨性待观察但穿了一个月目前没问题。透气性很好夏天不闷脚。", '[]'),
    (3, 8, None, 5, "儿子很喜欢，说穿着打篮球跳得更高了哈哈。Nike的品控还是靠谱的。", '[]'),
]

now = datetime.utcnow()
for uid, pid, oiid, rating, content, images in review_data:
    created = now - timedelta(days=abs(hash(content)) % 60 + 1)
    rv = Review(
        user_id=uid, product_id=pid, order_item_id=oiid,
        rating=rating, content=content, images=images,
        created_at=created
    )
    db.add(rv)

# 更新商品评价计数和评分
db.flush()
for pid in range(1, 9):
    reviews = db.query(Review).filter(Review.product_id == pid).all()
    if reviews:
        avg = sum(r.rating for r in reviews) / len(reviews)
        p = db.get(Product, pid)
        p.review_count = len(reviews)
        p.avg_rating = round(avg, 1)
        p.sales_count = len(reviews) * 800 + (pid * 100)  # 模拟销量
db.flush()

# ============================================================
# 2. 购物车数据 (Cart Items)
# ============================================================
print("插入购物车数据...")

cart_data = [
    (3, 1, 1),   # buyer, 华为256G, 数量1
    (3, 8, 2),   # buyer, ZARA连衣裙M码, 数量2
    (5, 11, 3),  # testapi, 坚果大礼包, 数量3
    (5, 14, 1),  # testapi, Nike42码, 数量1
]

for uid, sku_id, qty in cart_data:
    ci = CartItem(user_id=uid, sku_id=sku_id, quantity=qty)
    db.add(ci)
db.flush()

# ============================================================
# 3. 订单数据 (Orders + OrderItems + Shipping)
# ============================================================
print("插入订单数据...")

from decimal import Decimal
import random

base_time = now - timedelta(days=30)

# 生成订单号
def order_no(seq):
    return f"ZM{base_time.strftime('%Y%m%d')}{seq:04d}"

orders_data = [
    # (user_id, status, items: [(sku_id, qty)], carrier, tracking_no, days_ago, note)
    # 已完成订单 — Nike 鞋
    (3, "completed", [(13, 1), (14, 1)], "顺丰速运", "SF1234567890", 28, "请发顺丰"),
    # 已完成订单 — 三只松鼠
    (3, "completed", [(11, 5)], "中通快递", "ZT9876543210", 25, None),
    # 已收货待评价 — 兰蔻小黑瓶
    (3, "delivered", [(10, 1)], "顺丰速运", "SF1122334455", 7, "送朋友的礼物，麻烦包装好"),
    # 运输中 — 苏泊尔锅
    (3, "shipped", [(12, 1)], "圆通速递", "YT5566778899", 3, None),
    # 已支付待发货 — 华为手机
    (3, "paid", [(2, 1)], None, None, 1, "请尽快发货"),
    # 待支付 — MacBook + ZARA
    (3, "pending", [(5, 1), (8, 2)], None, None, 0, None),
    # testapi 的订单
    (5, "completed", [(14, 1)], "京东物流", "JD9988776655", 20, None),
    (5, "paid", [(4, 1)], None, None, 2, "希望是正品"),
    (5, "cancelled", [(9, 1)], None, None, 15, "买错了尺码，重新下单"),
]

order_id_map = {}

for idx, (uid, status, items, carrier, tracking, days_ago, remark) in enumerate(orders_data):
    order_time = now - timedelta(days=days_ago)
    ono = order_no(idx + 1)

    # 计算总金额
    total = Decimal('0')
    for sku_id, qty in items:
        sku = db.get(ProductSku, sku_id)
        total += sku.current_price * qty

    discount = Decimal(str(random.randint(0, min(50, int(total * Decimal('0.05'))))))
    payment = total - discount
    paid_at = order_time + timedelta(minutes=random.randint(5, 60)) if status != "pending" else None
    shipped_at = order_time + timedelta(hours=random.randint(12, 48)) if status in ("shipped", "delivered", "completed") else None
    delivered_at = order_time + timedelta(days=random.randint(1, 3)) if status in ("delivered", "completed") else None
    cancelled_at = order_time + timedelta(hours=random.randint(1, 6)) if status == "cancelled" else None

    addr = {
        "province": "广东省", "city": "深圳市", "district": "南山区",
        "detail": f"科技园路{random.randint(1,99)}号创新大厦",
        "zipCode": "518000"
    }

    order = Order(
        order_no=ono,
        user_id=uid,
        status=status,
        total_amount=total,
        discount_amount=discount,
        payment_amount=payment,
        payment_method="wechat_pay" if status != "pending" else None,
        shipping_address=addr,
        contact_name="张三" if uid == 3 else "李四",
        contact_phone="13800138000" if uid == 3 else "13900139000",
        remark=remark,
        paid_at=paid_at,
        shipped_at=shipped_at,
        delivered_at=delivered_at,
        cancelled_at=cancelled_at,
        expire_at=order_time + timedelta(minutes=15),
        created_at=order_time,
        updated_at=order_time
    )
    db.add(order)
    db.flush()
    order_id_map[idx] = order.id

    # 订单项
    for sku_id, qty in items:
        sku = db.get(ProductSku, sku_id)
        prod = db.get(Product, sku.product_id)
        oi = OrderItem(
            order_id=order.id,
            sku_id=sku_id,
            product_name=prod.name,
            sku_spec=sku.spec,
            unit_price=sku.current_price,
            quantity=qty,
            subtotal=sku.current_price * qty,
            product_image=prod.main_image or ""
        )
        db.add(oi)
        # 减少库存（模拟真实扣库存）
        sku.stock_quantity = max(0, sku.stock_quantity - qty)

    # 物流
    if carrier and tracking:
        ship = Shipping(
            order_id=order.id,
            carrier=carrier,
            tracking_no=tracking,
            shipped_at=shipped_at or order_time + timedelta(hours=24)
        )
        db.add(ship)

db.flush()

# ============================================================
# 4. 退款数据 (Refunds)
# ============================================================
print("插入退款数据...")

refund_data = [
    # (user_id, order_index, order_item_sku_id, reason, status, amount, days_ago)
    # 买家对ZARA连衣裙申请退款（已完成订单中的一个商品）
    (3, 5, 8, "quality", "approved", Decimal('299'), 5),
    # testapi取消的订单已有一条记录
    (5, 8, 9, "no_reason", "approved", Decimal('299'), 15),
]

for uid, order_idx, sku_id, reason, r_status, amount, days_ago in refund_data:
    refund_time = now - timedelta(days=days_ago)
    oid = order_id_map[order_idx]
    order = db.get(Order, oid)
    # 退款必须挂到具体订单项上（refund.order_item_id 非空）
    target_item = (
        db.query(OrderItem).filter(OrderItem.order_id == oid, OrderItem.sku_id == sku_id).first()
        or db.query(OrderItem).filter(OrderItem.order_id == oid).first()
    )

    rf_no = f"RF{refund_time.strftime('%Y%m%d')}{random.randint(100,999):03d}"
    approved_at = refund_time + timedelta(hours=random.randint(1, 24)) if r_status in ("approved", "processing", "done") else None
    completed_at = approved_at + timedelta(hours=random.randint(1, 12)) if r_status == "done" else approved_at + timedelta(hours=random.randint(1, 12)) if r_status == "approved" else None

    rf = Refund(
        refund_no=rf_no,
        order_id=oid,
        order_item_id=target_item.id if target_item else None,
        user_id=uid,
        reason=reason,
        description="商品与描述不符" if reason == "quality" else "不想要了",
        refund_amount=amount,
        status=r_status,
        reject_reason=None,
        approved_at=approved_at,
        completed_at=completed_at,
        created_at=refund_time
    )
    db.add(rf)

db.flush()

# ============================================================
# 5. 提交
# ============================================================
db.commit()
print("\n✅ 演示数据插入完成！")
print(f"   评价: {db.query(Review).count()} 条")
print(f"   购物车: {db.query(CartItem).count()} 条")
print(f"   订单: {db.query(Order).count()} 条")
print(f"   订单项: {db.query(OrderItem).count()} 条")
print(f"   物流: {db.query(Shipping).count()} 条")
print(f"   退款: {db.query(Refund).count()} 条")

# 更新销量
for p in db.query(Product).all():
    sold = db.query(OrderItem).join(Order).filter(
        OrderItem.sku_id.in_([s.id for s in p.skus]),
        Order.status.in_(["paid", "shipped", "delivered", "completed"])
    ).count()
    if sold > 0:
        p.sales_count = p.sales_count + sold
db.commit()

db.close()
print("   销量已同步更新")
