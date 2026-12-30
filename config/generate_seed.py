#!/usr/bin/env python3
"""
生成更丰富的 seed.sql 演示数据
运行：python config/generate_seed.py [config/seed_data.sql]
然后手动合并到 config/seed.sql 中
"""

import random
import json
import sys
from datetime import datetime, timedelta

random.seed(42)

# 原 seed.sql 中已经插入的 SKU 数量（id 1-15）
EXISTING_SKU_COUNT = 15

CATEGORIES = [
    (1, '数码电子', None, [
        (6, '手机'), (7, '电脑'), (8, '耳机'), (18, '智能手表'), (19, '平板'),
    ]),
    (2, '服饰鞋包', None, [
        (9, '男装'), (10, '女装'), (11, '鞋靴'), (20, '箱包'),
    ]),
    (3, '家居生活', None, [
        (12, '家纺'), (13, '厨具'), (21, '收纳'), (22, '灯具'),
    ]),
    (4, '美妆护肤', None, [
        (14, '面部护肤'), (15, '彩妆'), (23, '香氛'),
    ]),
    (5, '食品饮料', None, [
        (16, '零食'), (17, '饮料'), (24, '茶叶咖啡'),
    ]),
]

PRODUCTS = [
    # 数码电子
    ('iPhone 16 Pro', 'Apple', 6, 'A18 Pro 芯片，钛金属机身，4800 万像素主摄，支持 5 倍光学变焦。', ['旗舰','iOS','拍照'], 4599, 4.8, [
        ('IP16P-256-BK', {'颜色':'黑色钛金属','存储':'256GB'}, 8999, 8499, 80),
        ('IP16P-512-WH', {'颜色':'白色钛金属','存储':'512GB'}, 10999, 10299, 45),
    ]),
    ('小米 15 Ultra', '小米', 6, '徕卡影像，骁龙 8 至尊版，2K 等深微曲屏，6000mAh 电池。', ['影像','快充','旗舰'], 3892, 4.7, [
        ('XM15U-512-BK', {'颜色':'黑色','存储':'512GB'}, 6499, 5999, 120),
        ('XM15U-1TB-WH', {'颜色':'白色','存储':'1TB'}, 7499, 6999, 60),
    ]),
    ('Sony WH-1000XM6', 'Sony', 8, '行业领先降噪，30 小时续航，DSEE Extreme 升频技术。', ['降噪','头戴','音质'], 2156, 4.8, [
        ('SONY-XM6-BK', {'颜色':'黑色'}, 2999, 2499, 150),
        ('SONY-XM6-SL', {'颜色':'铂金银'}, 2999, 2599, 90),
    ]),
    ('Apple Watch Ultra 3', 'Apple', 18, '钛金属表壳，双频 GPS，100 米防水，深度与水温传感器。', ['户外','健康','旗舰'], 1342, 4.9, [
        ('AWU3-49-OB', {'颜色':'橙色海洋表带','尺寸':'49mm'}, 6499, 6299, 55),
    ]),
    ('iPad Pro M5', 'Apple', 19, 'M5 芯片，Liquid Retina XDR 显示屏，支持 Apple Pencil Pro。', ['平板','创作','M5'], 1876, 4.8, [
        ('IPAD-M5-11-256', {'颜色':'深空灰','存储':'256GB'}, 8999, 8499, 70),
        ('IPAD-M5-13-512', {'颜色':'银色','存储':'512GB'}, 12999, 12299, 35),
    ]),
    ('联想拯救者 Y9000P', 'Lenovo', 7, 'i9-14900HX + RTX 4090，2.5K 240Hz 屏，霜刃 Pro 散热。', ['游戏本','高性能','电竞'], 2567, 4.7, [
        ('LEGION-Y9P-32', {'内存':'32GB','存储':'1TB'}, 19999, 17999, 40),
    ]),
    # 服饰鞋包
    ('优衣库 AIRism T 恤', 'UNIQLO', 9, '凉感透气，快干舒适，基础百搭款。', ['基础款','凉感','百搭'], 4521, 4.5, [
        ('UNIQLO-T-WH-M', {'颜色':'白色','尺码':'M'}, 99, 79, 300),
        ('UNIQLO-T-BK-L', {'颜色':'黑色','尺码':'L'}, 99, 79, 280),
    ]),
    ('CK 经典牛仔外套', 'Calvin Klein', 9, '水洗丹宁，经典版型，四季可穿。', ['牛仔','经典','外套'], 987, 4.6, [
        ('CK-JACKET-M', {'颜色':'蓝色','尺码':'M'}, 1299, 899, 75),
        ('CK-JACKET-L', {'颜色':'蓝色','尺码':'L'}, 1299, 899, 60),
    ]),
    ('Nike Dunk Low', 'Nike', 11, '经典板鞋，复古配色，街头百搭。', ['板鞋','复古','潮流'], 6789, 4.7, [
        ('NK-DUNK-BW-42', {'颜色':'黑白熊猫','尺码':'42'}, 749, 699, 200),
        ('NK-DUNK-BW-43', {'颜色':'黑白熊猫','尺码':'43'}, 749, 699, 180),
    ]),
    ('Samsonite 新秀丽拉杆箱', 'Samsonite', 20, 'PC 材质轻量坚韧，TSA 海关锁，静音万向轮。', ['旅行','拉杆箱','商务'], 2341, 4.8, [
        ('SAM-20-BK', {'尺寸':'20寸','颜色':'黑色'}, 1599, 1299, 120),
        ('SAM-24-SL', {'尺寸':'24寸','颜色':'银色'}, 1899, 1599, 90),
    ]),
    # 家居生活
    ('戴森 V15 Detect', 'Dyson', 21, '激光探测微尘，230AW 强劲吸力，LCD 数显。', ['吸尘器','除螨','旗舰'], 3210, 4.8, [
        ('DYSON-V15', {'颜色':'镍色'}, 5499, 4999, 65),
    ]),
    ('小米空气净化器 5', '小米', 22, '除甲醛 PM2.5，静音睡眠模式，APP 智控。', ['净化','静音','智能家居'], 5678, 4.6, [
        ('MI-AIR5-WH', {'颜色':'白色'}, 899, 799, 150),
    ]),
    ('无印良品四件套', 'MUJI', 12, '水洗棉亲肤透气，简约素色，四季通用。', ['床品','简约','亲肤'], 1456, 4.5, [
        ('MUJI-4PC-15', {'尺寸':'1.5m床','颜色':'米白'}, 599, 459, 85),
        ('MUJI-4PC-18', {'尺寸':'1.8m床','颜色':'浅灰'}, 699, 559, 70),
    ]),
    # 美妆护肤
    ('SK-II 神仙水 230ml', 'SK-II', 14, 'PITERA 精华，调节水油平衡，改善肤质。', ['精华水','修护','热门'], 9823, 4.8, [
        ('SKII-230', {'规格':'230ml'}, 1690, 1390, 200),
    ]),
    ('YSL 小金条口红 21', 'YSL', 15, '哑光蓝调正红，显白不挑皮，高级妆感。', ['口红','哑光','显白'], 7654, 4.7, [
        ('YSL-21', {'色号':'N21'}, 395, 335, 250),
    ]),
    ('Diptyque 玫瑰香氛蜡烛', 'Diptyque', 23, '大马士革玫瑰与荔枝香，营造浪漫氛围。', ['香氛','蜡烛','礼物'], 2134, 4.9, [
        ('DIP-ROSE-190', {'规格':'190g'}, 590, 520, 90),
    ]),
    # 食品饮料
    ('费列罗榛果威化巧克力 48 粒', 'Ferrero', 16, '整颗榛果，浓郁可可，经典礼盒。', ['巧克力','礼盒','零食'], 8921, 4.8, [
        ('FR-48', {'规格':'48粒礼盒'}, 168, 138, 400),
    ]),
    ('三顿半数字星球咖啡 60 颗', '三顿半', 24, '超即溶精品咖啡，6 种风味，冷热即溶。', ['咖啡','速溶','办公'], 4567, 4.7, [
        ('SDD-60', {'规格':'60颗混合装'}, 319, 279, 180),
    ]),
    ('农夫山泉 NFC 橙汁 300ml×10', '农夫山泉', 17, '非浓缩还原，鲜果冷压榨，无添加。', ['果汁','健康','饮料'], 6789, 4.6, [
        ('NFC-OJ-10', {'规格':'300ml×10瓶'}, 79, 65, 300),
    ]),
]

REVIEW_TEMPLATES = {
    5: ['非常满意，超出预期！', '质量很好，物流也很快。', '强烈推荐，性价比很高。', '做工精细，使用体验很棒。'],
    4: ['整体不错，有点小贵。', '质量可以，颜色也好看。', '基本满意，会回购。', '物流快，包装完好。'],
    3: ['一般般，符合这个价位。', '有点色差，不过还能接受。', '功能正常，没有惊喜。'],
    2: ['质量一般，有些失望。', '物流太慢了，等了很久。', '和宣传的不太一样。'],
    1: ['不太满意，退货了。', '有瑕疵，不建议购买。', '体验很差。'],
}


def gen_reviews(product_ids, count_per_product=8):
    reviews = []
    rid = 1
    for pid in product_ids:
        for _ in range(count_per_product):
            rating = random.choices([5,4,3,2,1], weights=[50,30,12,5,3])[0]
            content = random.choice(REVIEW_TEMPLATES[rating])
            reviews.append((rid, pid, rating, content))
            rid += 1
    return reviews


def main():
    out_path = "config/seed_data.sql"
    if len(sys.argv) > 1:
        out_path = sys.argv[1]

    with open(out_path, "w", encoding="utf-8") as f:
        def w(line=""):
            f.write(line + "\n")

        w("-- ============================================")
        w("-- 智选商城 · 扩充演示种子数据")
        w("-- 由 generate_seed.py 生成")
        w("-- ============================================")
        w("USE zx_mall;")
        w()

        # 用户扩展
        w("-- 扩展买家用户")
        for i in range(4, 11):
            w(f"INSERT INTO users (username, password_hash, role, nickname, phone, email, is_active)")
            w(f"VALUES ('buyer{i}', '$2b$12$Kd7jkE8xR5mTvWnJqP2zY.zXlMjNhPkEaB8fHyJqTvWd3pK9xE8y', 'buyer', '测试用户{i}', '138001380{i:02d}', 'buyer{i}@test.com', 1);")
        w()

        # 分类扩展
        w("-- 扩展分类")
        for top_id, top_name, _, children in CATEGORIES:
            for child_id, child_name in children:
                w(f"INSERT INTO categories (id, name, parent_id, sort_order) VALUES ({child_id}, '{child_name}', {top_id}, {child_id}) ON DUPLICATE KEY UPDATE name=name;")
        w()

        # 商品 + SKU（显式指定 SKU id，确保后续订单、评价可引用）
        w("-- 扩展商品 + SKU")
        start_pid = 9
        product_ids = []
        sku_map = {}          # sku_id -> dict
        sku_id = EXISTING_SKU_COUNT + 1
        for idx, (name, brand, cat_id, desc, tags, sales, rating, skus) in enumerate(PRODUCTS):
            pid = start_pid + idx
            product_ids.append(pid)
            main_img = f'products/{pid}/main.jpg'
            detail_imgs = json.dumps([f'products/{pid}/detail_1.jpg', f'products/{pid}/detail_2.jpg'])
            tags_json = json.dumps(tags, ensure_ascii=False)
            w(f"INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)")
            w(f"VALUES ({pid}, '{name}', '{brand}', {cat_id}, '{desc}', '{main_img}', '{detail_imgs}', {sales}, {rating}, 0, '{tags_json}', 1);")
            for sku_code, spec, orig, curr, stock in skus:
                spec_json = json.dumps(spec, ensure_ascii=False)
                sku_img = f'products/{pid}/{sku_code}.jpg'
                w(f"INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES ({sku_id}, {pid}, '{sku_code}', '{spec_json}', {orig:.2f}, {curr:.2f}, {stock}, '{sku_img}');")
                sku_map[sku_id] = {
                    'sku_id': sku_id,
                    'product_id': pid,
                    'product_name': name,
                    'sku_code': sku_code,
                    'spec': spec_json,
                    'price': curr,
                    'image': main_img,
                }
                sku_id += 1
        w()

        all_product_ids = list(range(1, 9)) + product_ids
        all_sku_ids = list(sku_map.keys())

        # 评价
        reviews = gen_reviews(all_product_ids, count_per_product=8)
        w("-- 扩展评价（order_item_id 先占位为 1，演示用）")
        w("UPDATE reviews SET order_item_id = 1 WHERE order_item_id IS NULL;")
        for rid, pid, rating, content in reviews:
            uid = random.randint(3, 10)
            w(f"INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES ({uid}, {pid}, 1, {rating}, '{content}');")
        w()

        # 更新商品评价数
        w("-- 更新商品评价数与平均分")
        for pid in all_product_ids:
            w(f"UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = {pid}), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = {pid}) WHERE id = {pid};")
        w()

        # 订单
        w("-- 演示订单")
        base_date = datetime(2026, 6, 20, 10, 0, 0)
        orders = []
        order_item_id = 1
        oid = 1
        for status in ['pending', 'paid', 'shipped', 'delivered', 'completed', 'cancelled']:
            for _ in range(2):
                created = base_date + timedelta(hours=random.randint(0, 72))
                paid = created + timedelta(minutes=random.randint(5, 30)) if status in ['paid','shipped','delivered','completed'] else None
                shipped = paid + timedelta(hours=random.randint(1, 24)) if status in ['shipped','delivered','completed'] else None
                delivered = shipped + timedelta(days=random.randint(1, 3)) if status in ['delivered','completed'] else None

                # 每个订单 1-2 个商品，使用真实 SKU
                item_count = random.randint(1, 2)
                items = []
                total = 0.0
                for _ in range(item_count):
                    sid = random.choice(all_sku_ids)
                    sku = sku_map[sid]
                    qty = random.randint(1, 2)
                    subtotal = round(sku['price'] * qty, 2)
                    items.append({
                        'sku_id': sid,
                        'product_name': sku['product_name'],
                        'sku_spec': sku['spec'],
                        'unit_price': sku['price'],
                        'quantity': qty,
                        'subtotal': subtotal,
                        'product_image': sku['image'],
                    })
                    total += subtotal
                total = round(total, 2)

                order_no = f"ZM202606{oid:04d}"
                pay_method = random.choice(['wechat','alipay'])
                addr = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}'
                expired = created + timedelta(minutes=15) if status == 'pending' else None

                fields = [
                    f"order_no = '{order_no}'",
                    f"user_id = 3",
                    f"status = '{status}'",
                    f"total_amount = {total:.2f}",
                    f"discount_amount = 0.00",
                    f"payment_amount = {total:.2f}",
                    f"payment_method = '{pay_method}'" if status != 'pending' else "payment_method = NULL",
                    f"shipping_address = '{addr}'",
                    f"contact_phone = '13800138000'",
                    f"contact_name = '张三'",
                    f"created_at = '{created.strftime('%Y-%m-%d %H:%M:%S')}'",
                ]
                if paid: fields.append(f"paid_at = '{paid.strftime('%Y-%m-%d %H:%M:%S')}'")
                if shipped: fields.append(f"shipped_at = '{shipped.strftime('%Y-%m-%d %H:%M:%S')}'")
                if delivered: fields.append(f"delivered_at = '{delivered.strftime('%Y-%m-%d %H:%M:%S')}'")
                if expired: fields.append(f"expire_at = '{expired.strftime('%Y-%m-%d %H:%M:%S')}'")
                w(f"INSERT INTO orders SET {', '.join(fields)};")

                first_item_id = order_item_id
                for it in items:
                    w(f"INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES ({oid}, {it['sku_id']}, '{it['product_name']}', '{it['sku_spec']}', {it['unit_price']:.2f}, {it['quantity']}, {it['subtotal']:.2f}, '{it['product_image']}');")
                    order_item_id += 1

                orders.append({
                    'oid': oid,
                    'status': status,
                    'first_item_id': first_item_id,
                    'items': items,
                    'total': total,
                })
                oid += 1
        w()

        # 物流
        w("-- 演示物流")
        for o in orders:
            if o['status'] in ['shipped', 'delivered', 'completed']:
                carrier = random.choice(['顺丰','中通','圆通'])
                tracking = f"SF{random.randint(1000000000, 9999999999)}"
                w(f"INSERT INTO shipping (order_id, carrier, tracking_no) VALUES ({o['oid']}, '{carrier}', '{tracking}');")
        w()

        # 退款
        w("-- 演示退款申请")
        refund_order = orders[0]
        refund_item = refund_order['items'][0]
        w(f"INSERT INTO refunds (refund_no, order_id, order_item_id, user_id, reason, description, refund_amount, status) VALUES ('RF2026060001', {refund_order['oid']}, {refund_order['first_item_id']}, 3, 'quality', '商品有轻微瑕疵', {refund_item['subtotal']:.2f}, 'pending');")
        w()

        # 收藏
        w("-- 演示收藏")
        for pid in random.sample(product_ids, 6):
            w(f"INSERT INTO favorites (user_id, product_id) VALUES (3, {pid});")
        w()

        # 工单
        w("-- 演示工单")
        w(f"INSERT INTO tickets (ticket_no, user_id, title, description, status) VALUES ('TK2026060001', 3, '订单未收到货', '物流显示已签收但未收到包裹', 'open');")
        w(f"INSERT INTO tickets (ticket_no, user_id, title, description, status) VALUES ('TK2026060002', 3, '商品颜色发错', '下单黑色，收到白色', 'resolved');")
        w()


if __name__ == '__main__':
    main()
