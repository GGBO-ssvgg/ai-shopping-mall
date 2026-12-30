-- ============================================
-- 智选商城 · 种子数据
-- 版本：v2.1 | 日期：2026-06-26
-- 用法：执行 schema.sql 后再执行本文件
-- ⚠️ 密码 hash 为 bcrypt 示例值，正式使用时通过 FastAPI 接口注册生成
-- ============================================

USE zx_mall;

-- ============================================
-- 1. 用户种子
-- ============================================

-- 管理员 (密码: admin123)
INSERT INTO users (username, password_hash, role, nickname, email, is_active)
VALUES ('admin', '$2b$12$LJ3m4ys3GZfnYq6AX.JsleJqJfqJXQ0fXOZlPOnhZFsDQNUz7HhXi',
        'admin', '系统管理员', 'admin@zxmall.com', 1);

-- 旗舰店商家 (密码: merchant123)
INSERT INTO users (username, password_hash, role, nickname, email, is_active)
VALUES ('merchant', '$2b$12$HlYdR3ApJx7vFKmQy8Ws8eXYZkEmOvBYQ6Fq1PjMhEd0uPYTJPx9a',
        'merchant', '智选旗舰店', 'shop@zxmall.com', 1);

-- 测试买家 (密码: buyer123)
INSERT INTO users (username, password_hash, role, nickname, phone, email, is_active)
VALUES ('buyer', '$2b$12$Kd7jkE8xR5mTvWnJqP2zY.zXlMjNhPkEaB8fHyJqTvWd3pK9xE8y',
        'buyer', '测试用户', '13800138000', 'buyer@test.com', 1);

-- 收货地址
INSERT INTO addresses (user_id, receiver_name, phone, province, city, district, detail, is_default)
VALUES
(3, '张三', '13800138000', '广东省', '深圳市', '南山区', '科技园路1号创新大厦A座1201', 1),
(3, '张三', '13800138000', '广东省', '深圳市', '福田区', '华强北路200号赛格广场5楼', 0);

-- ============================================
-- 2. 商品分类 (5 一级 + 12 二级)
-- ============================================
INSERT INTO categories (id, name, parent_id, sort_order) VALUES
(1,  '数码电子', NULL, 1),
(2,  '服饰鞋包', NULL, 2),
(3,  '家居生活', NULL, 3),
(4,  '美妆护肤', NULL, 4),
(5,  '食品饮料', NULL, 5),
(6,  '手机',    1, 1),
(7,  '电脑',    1, 2),
(8,  '耳机',    1, 3),
(9,  '男装',    2, 1),
(10, '女装',    2, 2),
(11, '鞋靴',    2, 3),
(12, '家纺',    3, 1),
(13, '厨具',    3, 2),
(14, '面部护肤', 4, 1),
(15, '彩妆',    4, 2),
(16, '零食',    5, 1),
(17, '饮料',    5, 2);

-- ============================================
-- 3. 商品 + SKU 种子
-- ============================================

-- --- 手机 ---
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES
(1, '华为 Mate 70 Pro', '华为', 6,
 '华为旗舰手机，搭载麒麟9100芯片，支持卫星通信。6.8英寸OLED曲面屏，5000万像素超感知主摄。',
 'products/1/main.jpg',
 '["products/1/detail_1.jpg","products/1/detail_2.jpg","products/1/detail_3.jpg"]',
 3267, 4.8, 412,
 '["热卖","旗舰","AI手机","卫星通信"]', 1);

INSERT INTO product_skus (product_id, sku_code, spec, original_price, current_price, stock_quantity)
VALUES
(1, 'HW-M70P-256-BK', '{"颜色":"曜金黑","存储":"256GB"}', 6999.00, 6599.00, 128),
(1, 'HW-M70P-512-BK', '{"颜色":"曜金黑","存储":"512GB"}', 7999.00, 7599.00, 63),
(1, 'HW-M70P-1TB-BK', '{"颜色":"曜金黑","存储":"1TB"}',  8999.00, 8599.00, 22);

-- --- 耳机 ---
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES
(2, 'AirPods Pro 3', 'Apple', 8,
 'Apple 主动降噪无线耳机，H3芯片，自适应音频。续航6小时，配合充电盒可达30小时。',
 'products/2/main.jpg',
 '["products/2/detail_1.jpg","products/2/detail_2.jpg"]',
 5102, 4.7, 689,
 '["爆款","降噪","苹果","运动"]', 1);

INSERT INTO product_skus (product_id, sku_code, spec, original_price, current_price, stock_quantity)
VALUES
(2, 'AP-PRO3-WH', '{"颜色":"白色"}', 1899.00, 1699.00, 256);

-- --- 电脑 ---
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES
(3, 'MacBook Air M4', 'Apple', 7,
 'Apple M4芯片，8核CPU+10核GPU，16GB统一内存，256GB SSD。13.6英寸Liquid Retina，18小时续航。',
 'products/3/main.jpg',
 '["products/3/detail_1.jpg","products/3/detail_2.jpg"]',
 2156, 4.9, 298,
 '["新品","轻薄本","学生","办公"]', 1);

INSERT INTO product_skus (product_id, sku_code, spec, original_price, current_price, stock_quantity)
VALUES
(3, 'MBA-M4-16-SG', '{"颜色":"午夜色","内存":"16GB"}', 8999.00, 8499.00, 87),
(3, 'MBA-M4-24-SG', '{"颜色":"午夜色","内存":"24GB"}', 10499.00, 9999.00, 45);

-- --- 女装 ---
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES
(4, '2026夏装新款法式碎花连衣裙', 'ZARA', 10,
 '法式复古碎花连衣裙，雪纺面料透气轻盈。V领显瘦，收腰设计，适合日常通勤和约会。',
 'products/4/main.jpg',
 '["products/4/detail_1.jpg","products/4/detail_2.jpg"]',
 1583, 4.5, 201,
 '["夏季","连衣裙","法式","通勤"]', 1);

INSERT INTO product_skus (product_id, sku_code, spec, original_price, current_price, stock_quantity)
VALUES
(4, 'ZR-DR-S-BL', '{"颜色":"蓝底碎花","尺码":"S"}', 399.00, 299.00, 89),
(4, 'ZR-DR-M-BL', '{"颜色":"蓝底碎花","尺码":"M"}', 399.00, 299.00, 120),
(4, 'ZR-DR-L-BL', '{"颜色":"蓝底碎花","尺码":"L"}', 399.00, 299.00, 67);

-- --- 美妆护肤 ---
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES
(5, '兰蔻小黑瓶精华肌底液 50ml', 'Lancôme', 14,
 '兰蔻明星肌底液，含二裂酵母发酵产物，修护肌肤屏障，促进后续护肤品吸收。',
 'products/5/main.jpg',
 '["products/5/detail_1.jpg"]',
 876, 4.6, 125,
 '["精华","修护","进口","热门"]', 1);

INSERT INTO product_skus (product_id, sku_code, spec, original_price, current_price, stock_quantity)
VALUES
(5, 'LC-SEP-50', '{"规格":"50ml"}', 1150.00, 980.00, 156);

-- --- 零食 ---
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES
(6, '三只松鼠坚果大礼包 1818g', '三只松鼠', 16,
 '年货礼盒，含夏威夷果、巴旦木、腰果等8种坚果。每日坚果，健康零食首选。',
 'products/6/main.jpg',
 '["products/6/detail_1.jpg"]',
 4288, 4.4, 532,
 '["零食","礼盒","坚果","健康"]', 1);

INSERT INTO product_skus (product_id, sku_code, spec, original_price, current_price, stock_quantity)
VALUES
(6, 'SZS-NUT-1818', '{"规格":"1818g礼盒装"}', 168.00, 129.00, 420);

-- --- 厨具 ---
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES
(7, '苏泊尔不粘锅三件套', '苏泊尔', 13,
 '316L不锈钢炒锅+汤锅+煎锅三件套，物理不粘，燃气灶电磁炉通用。',
 'products/7/main.jpg',
 '["products/7/detail_1.jpg"]',
 1980, 4.3, 256,
 '["厨具","套装","不粘锅","家用"]', 1);

INSERT INTO product_skus (product_id, sku_code, spec, original_price, current_price, stock_quantity)
VALUES
(7, 'SB-SET-3', '{"规格":"三件套"}', 599.00, 459.00, 178);

-- --- 鞋靴 ---
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES
(8, 'Nike Air Max 270 男款气垫跑鞋', 'Nike', 11,
 'Nike Air Max 270，超大Max Air气垫，轻盈缓震。网面鞋面透气舒适，适合跑步和日常穿着。',
 'products/8/main.jpg',
 '["products/8/detail_1.jpg","products/8/detail_2.jpg"]',
 2654, 4.6, 378,
 '["跑鞋","气垫","运动","Nike"]', 1);

INSERT INTO product_skus (product_id, sku_code, spec, original_price, current_price, stock_quantity)
VALUES
(8, 'NK-AM270-40', '{"颜色":"黑白","尺码":"40"}', 1199.00, 899.00, 56),
(8, 'NK-AM270-42', '{"颜色":"黑白","尺码":"42"}', 1199.00, 899.00, 89),
(8, 'NK-AM270-44', '{"颜色":"黑白","尺码":"44"}', 1199.00, 899.00, 34);

-- ============================================
-- 4. Dify 应用配置种子（占位值，部署时替换）
-- ============================================
INSERT INTO dify_apps (app_key, app_name, app_type, dify_api_key, dify_app_id, endpoint_type) VALUES
('guide_agent',     '智能导购',    'chatflow', 'app-xxxxxxxxxxxx1', 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx1', 'chat-messages'),
('customer_agent',  '智能客服',    'chatflow', 'app-xxxxxxxxxxxx2', 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx2', 'chat-messages'),
('review_summary',  '评价总结',    'workflow', 'app-xxxxxxxxxxxx3', 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx3', 'workflows/run'),
('copywriting',     '商品文案生成','workflow', 'app-xxxxxxxxxxxx4', 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx4', 'workflows/run'),
('competitor',      '竞品分析',    'workflow', 'app-xxxxxxxxxxxx5', 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx5', 'workflows/run'),
('operation',       '运营洞察',    'workflow', 'app-xxxxxxxxxxxx6', 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx6', 'workflows/run');

-- ============================================
-- 5. 系统配置种子
-- ============================================
INSERT INTO system_configs (config_key, config_value, description) VALUES
('site_name',       '智选商城',            '商城名称'),
('contact_phone',   '400-888-0000',        '客服电话'),
('shipping_fee',    '0',                   '免运费阈值(元)');


-- ============================================
-- 智选商城 · 扩充演示种子数据
-- 由 generate_seed.py 生成
-- ============================================
USE zx_mall;

-- 扩展买家用户
INSERT INTO users (username, password_hash, role, nickname, phone, email, is_active)
VALUES ('buyer4', '$2b$12$Kd7jkE8xR5mTvWnJqP2zY.zXlMjNhPkEaB8fHyJqTvWd3pK9xE8y', 'buyer', '测试用户4', '13800138004', 'buyer4@test.com', 1);
INSERT INTO users (username, password_hash, role, nickname, phone, email, is_active)
VALUES ('buyer5', '$2b$12$Kd7jkE8xR5mTvWnJqP2zY.zXlMjNhPkEaB8fHyJqTvWd3pK9xE8y', 'buyer', '测试用户5', '13800138005', 'buyer5@test.com', 1);
INSERT INTO users (username, password_hash, role, nickname, phone, email, is_active)
VALUES ('buyer6', '$2b$12$Kd7jkE8xR5mTvWnJqP2zY.zXlMjNhPkEaB8fHyJqTvWd3pK9xE8y', 'buyer', '测试用户6', '13800138006', 'buyer6@test.com', 1);
INSERT INTO users (username, password_hash, role, nickname, phone, email, is_active)
VALUES ('buyer7', '$2b$12$Kd7jkE8xR5mTvWnJqP2zY.zXlMjNhPkEaB8fHyJqTvWd3pK9xE8y', 'buyer', '测试用户7', '13800138007', 'buyer7@test.com', 1);
INSERT INTO users (username, password_hash, role, nickname, phone, email, is_active)
VALUES ('buyer8', '$2b$12$Kd7jkE8xR5mTvWnJqP2zY.zXlMjNhPkEaB8fHyJqTvWd3pK9xE8y', 'buyer', '测试用户8', '13800138008', 'buyer8@test.com', 1);
INSERT INTO users (username, password_hash, role, nickname, phone, email, is_active)
VALUES ('buyer9', '$2b$12$Kd7jkE8xR5mTvWnJqP2zY.zXlMjNhPkEaB8fHyJqTvWd3pK9xE8y', 'buyer', '测试用户9', '13800138009', 'buyer9@test.com', 1);
INSERT INTO users (username, password_hash, role, nickname, phone, email, is_active)
VALUES ('buyer10', '$2b$12$Kd7jkE8xR5mTvWnJqP2zY.zXlMjNhPkEaB8fHyJqTvWd3pK9xE8y', 'buyer', '测试用户10', '13800138010', 'buyer10@test.com', 1);

-- 扩展分类
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (6, '手机', 1, 6) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (7, '电脑', 1, 7) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (8, '耳机', 1, 8) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (18, '智能手表', 1, 18) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (19, '平板', 1, 19) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (9, '男装', 2, 9) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (10, '女装', 2, 10) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (11, '鞋靴', 2, 11) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (20, '箱包', 2, 20) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (12, '家纺', 3, 12) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (13, '厨具', 3, 13) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (21, '收纳', 3, 21) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (22, '灯具', 3, 22) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (14, '面部护肤', 4, 14) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (15, '彩妆', 4, 15) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (23, '香氛', 4, 23) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (16, '零食', 5, 16) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (17, '饮料', 5, 17) ON DUPLICATE KEY UPDATE name=name;
INSERT INTO categories (id, name, parent_id, sort_order) VALUES (24, '茶叶咖啡', 5, 24) ON DUPLICATE KEY UPDATE name=name;

-- 扩展商品 + SKU
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (9, 'iPhone 16 Pro', 'Apple', 6, 'A18 Pro 芯片，钛金属机身，4800 万像素主摄，支持 5 倍光学变焦。', 'products/9/main.jpg', '["products/9/detail_1.jpg", "products/9/detail_2.jpg"]', 4599, 4.8, 0, '["旗舰", "iOS", "拍照"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (16, 9, 'IP16P-256-BK', '{"颜色": "黑色钛金属", "存储": "256GB"}', 8999.00, 8499.00, 80, 'products/9/IP16P-256-BK.jpg');
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (17, 9, 'IP16P-512-WH', '{"颜色": "白色钛金属", "存储": "512GB"}', 10999.00, 10299.00, 45, 'products/9/IP16P-512-WH.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (10, '小米 15 Ultra', '小米', 6, '徕卡影像，骁龙 8 至尊版，2K 等深微曲屏，6000mAh 电池。', 'products/10/main.jpg', '["products/10/detail_1.jpg", "products/10/detail_2.jpg"]', 3892, 4.7, 0, '["影像", "快充", "旗舰"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (18, 10, 'XM15U-512-BK', '{"颜色": "黑色", "存储": "512GB"}', 6499.00, 5999.00, 120, 'products/10/XM15U-512-BK.jpg');
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (19, 10, 'XM15U-1TB-WH', '{"颜色": "白色", "存储": "1TB"}', 7499.00, 6999.00, 60, 'products/10/XM15U-1TB-WH.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (11, 'Sony WH-1000XM6', 'Sony', 8, '行业领先降噪，30 小时续航，DSEE Extreme 升频技术。', 'products/11/main.jpg', '["products/11/detail_1.jpg", "products/11/detail_2.jpg"]', 2156, 4.8, 0, '["降噪", "头戴", "音质"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (20, 11, 'SONY-XM6-BK', '{"颜色": "黑色"}', 2999.00, 2499.00, 150, 'products/11/SONY-XM6-BK.jpg');
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (21, 11, 'SONY-XM6-SL', '{"颜色": "铂金银"}', 2999.00, 2599.00, 90, 'products/11/SONY-XM6-SL.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (12, 'Apple Watch Ultra 3', 'Apple', 18, '钛金属表壳，双频 GPS，100 米防水，深度与水温传感器。', 'products/12/main.jpg', '["products/12/detail_1.jpg", "products/12/detail_2.jpg"]', 1342, 4.9, 0, '["户外", "健康", "旗舰"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (22, 12, 'AWU3-49-OB', '{"颜色": "橙色海洋表带", "尺寸": "49mm"}', 6499.00, 6299.00, 55, 'products/12/AWU3-49-OB.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (13, 'iPad Pro M5', 'Apple', 19, 'M5 芯片，Liquid Retina XDR 显示屏，支持 Apple Pencil Pro。', 'products/13/main.jpg', '["products/13/detail_1.jpg", "products/13/detail_2.jpg"]', 1876, 4.8, 0, '["平板", "创作", "M5"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (23, 13, 'IPAD-M5-11-256', '{"颜色": "深空灰", "存储": "256GB"}', 8999.00, 8499.00, 70, 'products/13/IPAD-M5-11-256.jpg');
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (24, 13, 'IPAD-M5-13-512', '{"颜色": "银色", "存储": "512GB"}', 12999.00, 12299.00, 35, 'products/13/IPAD-M5-13-512.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (14, '联想拯救者 Y9000P', 'Lenovo', 7, 'i9-14900HX + RTX 4090，2.5K 240Hz 屏，霜刃 Pro 散热。', 'products/14/main.jpg', '["products/14/detail_1.jpg", "products/14/detail_2.jpg"]', 2567, 4.7, 0, '["游戏本", "高性能", "电竞"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (25, 14, 'LEGION-Y9P-32', '{"内存": "32GB", "存储": "1TB"}', 19999.00, 17999.00, 40, 'products/14/LEGION-Y9P-32.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (15, '优衣库 AIRism T 恤', 'UNIQLO', 9, '凉感透气，快干舒适，基础百搭款。', 'products/15/main.jpg', '["products/15/detail_1.jpg", "products/15/detail_2.jpg"]', 4521, 4.5, 0, '["基础款", "凉感", "百搭"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (26, 15, 'UNIQLO-T-WH-M', '{"颜色": "白色", "尺码": "M"}', 99.00, 79.00, 300, 'products/15/UNIQLO-T-WH-M.jpg');
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (27, 15, 'UNIQLO-T-BK-L', '{"颜色": "黑色", "尺码": "L"}', 99.00, 79.00, 280, 'products/15/UNIQLO-T-BK-L.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (16, 'CK 经典牛仔外套', 'Calvin Klein', 9, '水洗丹宁，经典版型，四季可穿。', 'products/16/main.jpg', '["products/16/detail_1.jpg", "products/16/detail_2.jpg"]', 987, 4.6, 0, '["牛仔", "经典", "外套"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (28, 16, 'CK-JACKET-M', '{"颜色": "蓝色", "尺码": "M"}', 1299.00, 899.00, 75, 'products/16/CK-JACKET-M.jpg');
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (29, 16, 'CK-JACKET-L', '{"颜色": "蓝色", "尺码": "L"}', 1299.00, 899.00, 60, 'products/16/CK-JACKET-L.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (17, 'Nike Dunk Low', 'Nike', 11, '经典板鞋，复古配色，街头百搭。', 'products/17/main.jpg', '["products/17/detail_1.jpg", "products/17/detail_2.jpg"]', 6789, 4.7, 0, '["板鞋", "复古", "潮流"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (30, 17, 'NK-DUNK-BW-42', '{"颜色": "黑白熊猫", "尺码": "42"}', 749.00, 699.00, 200, 'products/17/NK-DUNK-BW-42.jpg');
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (31, 17, 'NK-DUNK-BW-43', '{"颜色": "黑白熊猫", "尺码": "43"}', 749.00, 699.00, 180, 'products/17/NK-DUNK-BW-43.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (18, 'Samsonite 新秀丽拉杆箱', 'Samsonite', 20, 'PC 材质轻量坚韧，TSA 海关锁，静音万向轮。', 'products/18/main.jpg', '["products/18/detail_1.jpg", "products/18/detail_2.jpg"]', 2341, 4.8, 0, '["旅行", "拉杆箱", "商务"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (32, 18, 'SAM-20-BK', '{"尺寸": "20寸", "颜色": "黑色"}', 1599.00, 1299.00, 120, 'products/18/SAM-20-BK.jpg');
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (33, 18, 'SAM-24-SL', '{"尺寸": "24寸", "颜色": "银色"}', 1899.00, 1599.00, 90, 'products/18/SAM-24-SL.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (19, '戴森 V15 Detect', 'Dyson', 21, '激光探测微尘，230AW 强劲吸力，LCD 数显。', 'products/19/main.jpg', '["products/19/detail_1.jpg", "products/19/detail_2.jpg"]', 3210, 4.8, 0, '["吸尘器", "除螨", "旗舰"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (34, 19, 'DYSON-V15', '{"颜色": "镍色"}', 5499.00, 4999.00, 65, 'products/19/DYSON-V15.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (20, '小米空气净化器 5', '小米', 22, '除甲醛 PM2.5，静音睡眠模式，APP 智控。', 'products/20/main.jpg', '["products/20/detail_1.jpg", "products/20/detail_2.jpg"]', 5678, 4.6, 0, '["净化", "静音", "智能家居"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (35, 20, 'MI-AIR5-WH', '{"颜色": "白色"}', 899.00, 799.00, 150, 'products/20/MI-AIR5-WH.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (21, '无印良品四件套', 'MUJI', 12, '水洗棉亲肤透气，简约素色，四季通用。', 'products/21/main.jpg', '["products/21/detail_1.jpg", "products/21/detail_2.jpg"]', 1456, 4.5, 0, '["床品", "简约", "亲肤"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (36, 21, 'MUJI-4PC-15', '{"尺寸": "1.5m床", "颜色": "米白"}', 599.00, 459.00, 85, 'products/21/MUJI-4PC-15.jpg');
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (37, 21, 'MUJI-4PC-18', '{"尺寸": "1.8m床", "颜色": "浅灰"}', 699.00, 559.00, 70, 'products/21/MUJI-4PC-18.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (22, 'SK-II 神仙水 230ml', 'SK-II', 14, 'PITERA 精华，调节水油平衡，改善肤质。', 'products/22/main.jpg', '["products/22/detail_1.jpg", "products/22/detail_2.jpg"]', 9823, 4.8, 0, '["精华水", "修护", "热门"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (38, 22, 'SKII-230', '{"规格": "230ml"}', 1690.00, 1390.00, 200, 'products/22/SKII-230.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (23, 'YSL 小金条口红 21', 'YSL', 15, '哑光蓝调正红，显白不挑皮，高级妆感。', 'products/23/main.jpg', '["products/23/detail_1.jpg", "products/23/detail_2.jpg"]', 7654, 4.7, 0, '["口红", "哑光", "显白"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (39, 23, 'YSL-21', '{"色号": "N21"}', 395.00, 335.00, 250, 'products/23/YSL-21.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (24, 'Diptyque 玫瑰香氛蜡烛', 'Diptyque', 23, '大马士革玫瑰与荔枝香，营造浪漫氛围。', 'products/24/main.jpg', '["products/24/detail_1.jpg", "products/24/detail_2.jpg"]', 2134, 4.9, 0, '["香氛", "蜡烛", "礼物"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (40, 24, 'DIP-ROSE-190', '{"规格": "190g"}', 590.00, 520.00, 90, 'products/24/DIP-ROSE-190.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (25, '费列罗榛果威化巧克力 48 粒', 'Ferrero', 16, '整颗榛果，浓郁可可，经典礼盒。', 'products/25/main.jpg', '["products/25/detail_1.jpg", "products/25/detail_2.jpg"]', 8921, 4.8, 0, '["巧克力", "礼盒", "零食"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (41, 25, 'FR-48', '{"规格": "48粒礼盒"}', 168.00, 138.00, 400, 'products/25/FR-48.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (26, '三顿半数字星球咖啡 60 颗', '三顿半', 24, '超即溶精品咖啡，6 种风味，冷热即溶。', 'products/26/main.jpg', '["products/26/detail_1.jpg", "products/26/detail_2.jpg"]', 4567, 4.7, 0, '["咖啡", "速溶", "办公"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (42, 26, 'SDD-60', '{"规格": "60颗混合装"}', 319.00, 279.00, 180, 'products/26/SDD-60.jpg');
INSERT INTO products (id, name, brand, category_id, description, main_image, detail_images, sales_count, avg_rating, review_count, tags, is_on_sale)
VALUES (27, '农夫山泉 NFC 橙汁 300ml×10', '农夫山泉', 17, '非浓缩还原，鲜果冷压榨，无添加。', 'products/27/main.jpg', '["products/27/detail_1.jpg", "products/27/detail_2.jpg"]', 6789, 4.6, 0, '["果汁", "健康", "饮料"]', 1);
INSERT INTO product_skus (id, product_id, sku_code, spec, original_price, current_price, stock_quantity, image) VALUES (43, 27, 'NFC-OJ-10', '{"规格": "300ml×10瓶"}', 79.00, 65.00, 300, 'products/27/NFC-OJ-10.jpg');

-- 扩展评价（order_item_id 先占位为 1，演示用）
UPDATE reviews SET order_item_id = 1 WHERE order_item_id IS NULL;
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 1, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 1, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 1, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 1, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 1, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 1, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 1, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 1, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 2, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 2, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 2, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 2, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 2, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 2, 1, 2, '物流太慢了，等了很久。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 2, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 2, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 3, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 3, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 3, 1, 1, '有瑕疵，不建议购买。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 3, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 3, 1, 3, '功能正常，没有惊喜。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 3, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 3, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 3, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 4, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 4, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 4, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 4, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 4, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 4, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 4, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 4, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 5, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 5, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 5, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 5, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 5, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 5, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 5, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 5, 1, 3, '功能正常，没有惊喜。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 6, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 6, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 6, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 6, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 6, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 6, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 6, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 6, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 7, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 7, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 7, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 7, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 7, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 7, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 7, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 7, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 8, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 8, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 8, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 8, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 8, 1, 2, '和宣传的不太一样。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 8, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 8, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 8, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 9, 1, 3, '功能正常，没有惊喜。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 9, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 9, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 9, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 9, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 9, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 9, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 9, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 10, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 10, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 10, 1, 3, '功能正常，没有惊喜。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 10, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 10, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 10, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 10, 1, 2, '和宣传的不太一样。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 10, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 11, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 11, 1, 1, '体验很差。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 11, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 11, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 11, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 11, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 11, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 11, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 12, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 12, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 12, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 12, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 12, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 12, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 12, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 12, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 13, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 13, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 13, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 13, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 13, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 13, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 13, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 13, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 14, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 14, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 14, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 14, 1, 2, '质量一般，有些失望。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 14, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 14, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 14, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 14, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 15, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 15, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 15, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 15, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 15, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 15, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 15, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 15, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 16, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 16, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 16, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 16, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 16, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 16, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 16, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 16, 1, 2, '质量一般，有些失望。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 17, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 17, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 17, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 17, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 17, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 17, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 17, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 17, 1, 2, '质量一般，有些失望。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 18, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 18, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 18, 1, 3, '功能正常，没有惊喜。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 18, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 18, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 18, 1, 2, '质量一般，有些失望。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 18, 1, 2, '质量一般，有些失望。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 18, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 19, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 19, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 19, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 19, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 19, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 19, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 19, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 19, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 20, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 20, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 20, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 20, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 20, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 20, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 20, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 20, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 21, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 21, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 21, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 21, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 21, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 21, 1, 1, '体验很差。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 21, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 21, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 22, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 22, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 22, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 22, 1, 3, '功能正常，没有惊喜。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 22, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 22, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 22, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 22, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 23, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 23, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 23, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 23, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 23, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 23, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 23, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 23, 1, 2, '质量一般，有些失望。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 24, 1, 3, '有点色差，不过还能接受。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (3, 24, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 24, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 24, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 24, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 24, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 24, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 24, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 25, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 25, 1, 2, '物流太慢了，等了很久。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 25, 1, 4, '整体不错，有点小贵。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (9, 25, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 25, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 25, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 25, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 25, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 26, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 26, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 26, 1, 5, '非常满意，超出预期！');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 26, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 26, 1, 5, '强烈推荐，性价比很高。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (8, 26, 1, 5, '做工精细，使用体验很棒。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 26, 1, 4, '物流快，包装完好。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (5, 26, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 27, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 27, 1, 4, '基本满意，会回购。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (10, 27, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 27, 1, 4, '质量可以，颜色也好看。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 27, 1, 3, '一般般，符合这个价位。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (4, 27, 1, 5, '质量很好，物流也很快。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (6, 27, 1, 1, '体验很差。');
INSERT INTO reviews (user_id, product_id, order_item_id, rating, content) VALUES (7, 27, 1, 3, '一般般，符合这个价位。');

-- 更新商品评价数与平均分
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 1), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 1) WHERE id = 1;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 2), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 2) WHERE id = 2;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 3), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 3) WHERE id = 3;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 4), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 4) WHERE id = 4;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 5), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 5) WHERE id = 5;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 6), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 6) WHERE id = 6;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 7), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 7) WHERE id = 7;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 8), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 8) WHERE id = 8;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 9), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 9) WHERE id = 9;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 10), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 10) WHERE id = 10;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 11), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 11) WHERE id = 11;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 12), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 12) WHERE id = 12;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 13), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 13) WHERE id = 13;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 14), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 14) WHERE id = 14;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 15), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 15) WHERE id = 15;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 16), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 16) WHERE id = 16;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 17), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 17) WHERE id = 17;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 18), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 18) WHERE id = 18;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 19), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 19) WHERE id = 19;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 20), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 20) WHERE id = 20;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 21), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 21) WHERE id = 21;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 22), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 22) WHERE id = 22;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 23), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 23) WHERE id = 23;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 24), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 24) WHERE id = 24;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 25), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 25) WHERE id = 25;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 26), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 26) WHERE id = 26;
UPDATE products SET review_count = (SELECT COUNT(*) FROM reviews WHERE product_id = 27), avg_rating = (SELECT ROUND(AVG(rating),1) FROM reviews WHERE product_id = 27) WHERE id = 27;

-- 演示订单
INSERT INTO orders SET order_no = 'ZM2026060001', user_id = 3, status = 'pending', total_amount = 13697.00, discount_amount = 0.00, payment_amount = 13697.00, payment_method = NULL, shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-21 15:00:00', expire_at = '2026-06-21 15:15:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (1, 21, 'Sony WH-1000XM6', '{"颜色": "铂金银"}', 2599.00, 2, 5198.00, 'products/11/main.jpg');
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (1, 16, 'iPhone 16 Pro', '{"颜色": "黑色钛金属", "存储": "256GB"}', 8499.00, 1, 8499.00, 'products/9/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060002', user_id = 3, status = 'pending', total_amount = 3198.00, discount_amount = 0.00, payment_amount = 3198.00, payment_method = NULL, shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-20 15:00:00', expire_at = '2026-06-20 15:15:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (2, 33, 'Samsonite 新秀丽拉杆箱', '{"尺寸": "24寸", "颜色": "银色"}', 1599.00, 2, 3198.00, 'products/18/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060003', user_id = 3, status = 'paid', total_amount = 9998.00, discount_amount = 0.00, payment_amount = 9998.00, payment_method = 'alipay', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-23 00:00:00', paid_at = '2026-06-23 00:08:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (3, 34, '戴森 V15 Detect', '{"颜色": "镍色"}', 4999.00, 2, 9998.00, 'products/19/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060004', user_id = 3, status = 'paid', total_amount = 27197.00, discount_amount = 0.00, payment_amount = 27197.00, payment_method = 'wechat', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-22 23:00:00', paid_at = '2026-06-22 23:19:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (4, 21, 'Sony WH-1000XM6', '{"颜色": "铂金银"}', 2599.00, 1, 2599.00, 'products/11/main.jpg');
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (4, 24, 'iPad Pro M5', '{"颜色": "银色", "存储": "512GB"}', 12299.00, 2, 24598.00, 'products/13/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060005', user_id = 3, status = 'shipped', total_amount = 4999.00, discount_amount = 0.00, payment_amount = 4999.00, payment_method = 'wechat', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-20 18:00:00', paid_at = '2026-06-20 18:17:00', shipped_at = '2026-06-21 10:17:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (5, 34, '戴森 V15 Detect', '{"颜色": "镍色"}', 4999.00, 1, 4999.00, 'products/19/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060006', user_id = 3, status = 'shipped', total_amount = 19997.00, discount_amount = 0.00, payment_amount = 19997.00, payment_method = 'wechat', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-21 05:00:00', paid_at = '2026-06-21 05:30:00', shipped_at = '2026-06-22 00:30:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (6, 18, '小米 15 Ultra', '{"颜色": "黑色", "存储": "512GB"}', 5999.00, 1, 5999.00, 'products/10/main.jpg');
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (6, 19, '小米 15 Ultra', '{"颜色": "白色", "存储": "1TB"}', 6999.00, 2, 13998.00, 'products/10/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060007', user_id = 3, status = 'delivered', total_amount = 18129.00, discount_amount = 0.00, payment_amount = 18129.00, payment_method = 'wechat', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-23 04:00:00', paid_at = '2026-06-23 04:17:00', shipped_at = '2026-06-23 19:17:00', delivered_at = '2026-06-25 19:17:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (7, 43, '农夫山泉 NFC 橙汁 300ml×10', '{"规格": "300ml×10瓶"}', 65.00, 2, 130.00, 'products/27/main.jpg');
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (7, 25, '联想拯救者 Y9000P', '{"内存": "32GB", "存储": "1TB"}', 17999.00, 1, 17999.00, 'products/14/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060008', user_id = 3, status = 'delivered', total_amount = 2599.00, discount_amount = 0.00, payment_amount = 2599.00, payment_method = 'wechat', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-21 12:00:00', paid_at = '2026-06-21 12:25:00', shipped_at = '2026-06-21 19:25:00', delivered_at = '2026-06-23 19:25:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (8, 21, 'Sony WH-1000XM6', '{"颜色": "铂金银"}', 2599.00, 1, 2599.00, 'products/11/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060009', user_id = 3, status = 'completed', total_amount = 19397.00, discount_amount = 0.00, payment_amount = 19397.00, payment_method = 'wechat', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-23 08:00:00', paid_at = '2026-06-23 08:07:00', shipped_at = '2026-06-23 14:07:00', delivered_at = '2026-06-24 14:07:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (9, 30, 'Nike Dunk Low', '{"颜色": "黑白熊猫", "尺码": "42"}', 699.00, 2, 1398.00, 'products/17/main.jpg');
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (9, 25, '联想拯救者 Y9000P', '{"内存": "32GB", "存储": "1TB"}', 17999.00, 1, 17999.00, 'products/14/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060010', user_id = 3, status = 'completed', total_amount = 18298.00, discount_amount = 0.00, payment_amount = 18298.00, payment_method = 'alipay', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-21 22:00:00', paid_at = '2026-06-21 22:27:00', shipped_at = '2026-06-22 08:27:00', delivered_at = '2026-06-25 08:27:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (10, 18, '小米 15 Ultra', '{"颜色": "黑色", "存储": "512GB"}', 5999.00, 1, 5999.00, 'products/10/main.jpg');
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (10, 24, 'iPad Pro M5', '{"颜色": "银色", "存储": "512GB"}', 12299.00, 1, 12299.00, 'products/13/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060011', user_id = 3, status = 'cancelled', total_amount = 459.00, discount_amount = 0.00, payment_amount = 459.00, payment_method = 'alipay', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-21 00:00:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (11, 36, '无印良品四件套', '{"尺寸": "1.5m床", "颜色": "米白"}', 459.00, 1, 459.00, 'products/21/main.jpg');
INSERT INTO orders SET order_no = 'ZM2026060012', user_id = 3, status = 'cancelled', total_amount = 10299.00, discount_amount = 0.00, payment_amount = 10299.00, payment_method = 'alipay', shipping_address = '{"receiver":"张三","phone":"13800138000","province":"广东省","city":"深圳市","district":"南山区","detail":"科技园路1号"}', contact_phone = '13800138000', contact_name = '张三', created_at = '2026-06-21 04:00:00';
INSERT INTO order_items (order_id, sku_id, product_name, sku_spec, unit_price, quantity, subtotal, product_image) VALUES (12, 17, 'iPhone 16 Pro', '{"颜色": "白色钛金属", "存储": "512GB"}', 10299.00, 1, 10299.00, 'products/9/main.jpg');

-- 演示物流
INSERT INTO shipping (order_id, carrier, tracking_no) VALUES (5, '圆通', 'SF6534540349');
INSERT INTO shipping (order_id, carrier, tracking_no) VALUES (6, '顺丰', 'SF7614170462');
INSERT INTO shipping (order_id, carrier, tracking_no) VALUES (7, '中通', 'SF9935429720');
INSERT INTO shipping (order_id, carrier, tracking_no) VALUES (8, '顺丰', 'SF9115009532');
INSERT INTO shipping (order_id, carrier, tracking_no) VALUES (9, '圆通', 'SF2075321966');
INSERT INTO shipping (order_id, carrier, tracking_no) VALUES (10, '顺丰', 'SF8822944679');

-- 演示退款申请
INSERT INTO refunds (refund_no, order_id, order_item_id, user_id, reason, description, refund_amount, status) VALUES ('RF2026060001', 1, 1, 3, 'quality', '商品有轻微瑕疵', 5198.00, 'pending');

-- 演示收藏
INSERT INTO favorites (user_id, product_id) VALUES (3, 27);
INSERT INTO favorites (user_id, product_id) VALUES (3, 10);
INSERT INTO favorites (user_id, product_id) VALUES (3, 14);
INSERT INTO favorites (user_id, product_id) VALUES (3, 24);
INSERT INTO favorites (user_id, product_id) VALUES (3, 17);
INSERT INTO favorites (user_id, product_id) VALUES (3, 19);

-- 演示工单
INSERT INTO tickets (ticket_no, user_id, title, description, status) VALUES ('TK2026060001', 3, '订单未收到货', '物流显示已签收但未收到包裹', 'open');
INSERT INTO tickets (ticket_no, user_id, title, description, status) VALUES ('TK2026060002', 3, '商品颜色发错', '下单黑色，收到白色', 'resolved');

