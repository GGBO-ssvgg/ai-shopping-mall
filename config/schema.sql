-- ============================================
-- 智选商城 · 数据库初始化 DDL
-- 版本：v2.1 | 日期：2026-06-26
-- Engine: InnoDB | Charset: utf8mb4_unicode_ci
-- 用法：DataGrip 连接线上 MySQL，全选执行
-- ============================================

CREATE DATABASE IF NOT EXISTS zx_mall
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE zx_mall;

-- -------------------------------------------
-- 1. 用户表
-- -------------------------------------------
CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('buyer','merchant','admin') NOT NULL DEFAULT 'buyer',
  avatar VARCHAR(500) COMMENT 'MinIO 路径',
  nickname VARCHAR(50),
  phone VARCHAR(20),
  email VARCHAR(100),
  gender ENUM('male','female','other'),
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_users_role (role),
  INDEX idx_users_phone (phone)
) COMMENT '用户';

-- -------------------------------------------
-- 2. 收货地址表
-- -------------------------------------------
CREATE TABLE addresses (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  receiver_name VARCHAR(50) NOT NULL,
  phone VARCHAR(20) NOT NULL,
  province VARCHAR(20) NOT NULL,
  city VARCHAR(20) NOT NULL,
  district VARCHAR(20) NOT NULL,
  detail VARCHAR(200) NOT NULL,
  is_default TINYINT(1) DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_addr_user (user_id)
) COMMENT '收货地址';

-- -------------------------------------------
-- 3. 商品分类表
-- -------------------------------------------
CREATE TABLE categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(50) NOT NULL,
  icon VARCHAR(200),
  parent_id INT DEFAULT NULL,
  sort_order INT DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (parent_id) REFERENCES categories(id) ON DELETE SET NULL,
  INDEX idx_cat_parent (parent_id)
) COMMENT '商品分类';

-- -------------------------------------------
-- 4. 商品表
-- -------------------------------------------
CREATE TABLE products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(200) NOT NULL,
  brand VARCHAR(50),
  category_id INT NOT NULL,
  description TEXT,
  main_image VARCHAR(500) COMMENT 'MinIO 主图路径',
  detail_images JSON COMMENT 'MinIO 详情图路径数组',
  sales_count INT DEFAULT 0,
  avg_rating DECIMAL(2,1) DEFAULT 0,
  review_count INT DEFAULT 0,
  tags JSON COMMENT 'AI 标签',
  is_on_sale TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (category_id) REFERENCES categories(id),
  INDEX idx_prod_cat (category_id),
  INDEX idx_prod_sales (sales_count DESC),
  INDEX idx_prod_rating (avg_rating DESC),
  FULLTEXT INDEX ft_prod_name_desc (name, description)
) COMMENT '商品';

-- -------------------------------------------
-- 5. 商品规格 SKU 表
-- -------------------------------------------
CREATE TABLE product_skus (
  id INT AUTO_INCREMENT PRIMARY KEY,
  product_id INT NOT NULL,
  sku_code VARCHAR(50) NOT NULL UNIQUE,
  spec JSON NOT NULL COMMENT '{"颜色":"黑","尺寸":"XL"}',
  original_price DECIMAL(10,2) NOT NULL,
  current_price DECIMAL(10,2) NOT NULL,
  stock_quantity INT NOT NULL DEFAULT 0,
  warning_threshold INT DEFAULT 20,
  danger_threshold INT DEFAULT 5,
  image VARCHAR(500) COMMENT 'MinIO SKU 图片路径',
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
  INDEX idx_sku_product (product_id),
  INDEX idx_sku_code (sku_code)
) COMMENT '商品 SKU';

-- -------------------------------------------
-- 6. 购物车表
-- -------------------------------------------
CREATE TABLE cart_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  sku_id INT NOT NULL,
  quantity INT NOT NULL DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (sku_id) REFERENCES product_skus(id) ON DELETE CASCADE,
  UNIQUE INDEX uq_cart_user_sku (user_id, sku_id),
  INDEX idx_cart_user (user_id),
  INDEX idx_cart_created (created_at)
) COMMENT '购物车';

-- -------------------------------------------
-- 7. 订单表
-- -------------------------------------------
CREATE TABLE orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_no VARCHAR(20) NOT NULL UNIQUE COMMENT 'ZM+日期+序列',
  user_id INT NOT NULL,
  status ENUM('pending','paid','shipped','delivered','completed','cancelled') NOT NULL DEFAULT 'pending',
  total_amount DECIMAL(10,2) NOT NULL,
  discount_amount DECIMAL(10,2) DEFAULT 0,
  payment_amount DECIMAL(10,2) NOT NULL,
  payment_method VARCHAR(20),
  shipping_address JSON NOT NULL COMMENT '收货地址快照',
  contact_phone VARCHAR(20) NOT NULL,
  contact_name VARCHAR(50) NOT NULL,
  remark VARCHAR(200),
  paid_at DATETIME,
  shipped_at DATETIME,
  delivered_at DATETIME,
  cancelled_at DATETIME,
  expire_at DATETIME COMMENT '支付过期时间',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  INDEX idx_order_user (user_id),
  INDEX idx_order_status (status),
  INDEX idx_order_no (order_no),
  INDEX idx_order_expire (expire_at)
) COMMENT '订单';

-- -------------------------------------------
-- 8. 订单商品表
-- -------------------------------------------
CREATE TABLE order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL,
  sku_id INT NOT NULL,
  product_name VARCHAR(200) NOT NULL COMMENT '快照',
  sku_spec JSON NOT NULL COMMENT '规格快照',
  unit_price DECIMAL(10,2) NOT NULL COMMENT '单价快照',
  quantity INT NOT NULL,
  subtotal DECIMAL(10,2) NOT NULL,
  product_image VARCHAR(500) COMMENT '商品图快照',
  FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
  FOREIGN KEY (sku_id) REFERENCES product_skus(id),
  INDEX idx_oi_order (order_id)
) COMMENT '订单商品';

-- -------------------------------------------
-- 9. 物流记录表
-- -------------------------------------------
CREATE TABLE shipping (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT NOT NULL UNIQUE,
  carrier VARCHAR(50) NOT NULL COMMENT '快递公司',
  tracking_no VARCHAR(50) NOT NULL COMMENT '快递单号',
  shipped_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE
) COMMENT '物流记录';

-- -------------------------------------------
-- 10. 退款单表
-- -------------------------------------------
CREATE TABLE refunds (
  id INT AUTO_INCREMENT PRIMARY KEY,
  refund_no VARCHAR(20) NOT NULL UNIQUE COMMENT 'RF+日期+序列',
  order_id INT NOT NULL,
  order_item_id INT NOT NULL COMMENT '退哪个商品',
  user_id INT NOT NULL,
  reason ENUM('quality','wrong','damaged','no_reason','other') NOT NULL,
  description TEXT,
  refund_amount DECIMAL(10,2) NOT NULL,
  status ENUM('pending','approved','processing','done','rejected') NOT NULL DEFAULT 'pending',
  reject_reason VARCHAR(200),
  approved_at DATETIME,
  completed_at DATETIME,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (order_id) REFERENCES orders(id),
  FOREIGN KEY (order_item_id) REFERENCES order_items(id),
  FOREIGN KEY (user_id) REFERENCES users(id),
  INDEX idx_refund_order (order_id),
  INDEX idx_refund_user (user_id),
  INDEX idx_refund_status (status),
  INDEX idx_refund_no (refund_no)
) COMMENT '退款单';

-- -------------------------------------------
-- 11. 收藏表
-- -------------------------------------------
CREATE TABLE favorites (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  product_id INT NOT NULL,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
  UNIQUE INDEX uq_fav_user_prod (user_id, product_id)
) COMMENT '收藏';

-- -------------------------------------------
-- 12. 评价表
-- -------------------------------------------
CREATE TABLE reviews (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  product_id INT NOT NULL,
  order_item_id INT NOT NULL,
  rating TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
  content TEXT,
  images JSON COMMENT 'MinIO 图片路径数组',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (product_id) REFERENCES products(id),
  FOREIGN KEY (order_item_id) REFERENCES order_items(id),
  INDEX idx_review_product (product_id),
  INDEX idx_review_rating (rating)
) COMMENT '评价';

-- -------------------------------------------
-- 13. 工单表
-- -------------------------------------------
CREATE TABLE tickets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  ticket_no VARCHAR(20) NOT NULL UNIQUE COMMENT 'TK+日期+序列',
  user_id INT NOT NULL,
  chat_session_id INT,
  title VARCHAR(200) NOT NULL,
  description TEXT NOT NULL,
  status ENUM('open','assigned','resolved','closed') NOT NULL DEFAULT 'open',
  assignee_id INT,
  resolution TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (assignee_id) REFERENCES users(id),
  INDEX idx_ticket_user (user_id),
  INDEX idx_ticket_status (status),
  INDEX idx_ticket_no (ticket_no)
) COMMENT '工单';

-- -------------------------------------------
-- 14. Dify 应用配置表
-- -------------------------------------------
CREATE TABLE dify_apps (
  id INT AUTO_INCREMENT PRIMARY KEY,
  app_key VARCHAR(50) NOT NULL UNIQUE COMMENT '内部标识',
  app_name VARCHAR(100) NOT NULL COMMENT '显示名称',
  app_type ENUM('chatflow','workflow') NOT NULL,
  dify_api_key VARCHAR(255) NOT NULL COMMENT 'Dify API Key',
  dify_app_id VARCHAR(100) NOT NULL COMMENT 'Dify 平台 App ID',
  endpoint_type ENUM('chat-messages','workflows/run') NOT NULL,
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT 'Dify 应用配置';

-- -------------------------------------------
-- 15. AI 对话会话表
-- -------------------------------------------
CREATE TABLE ai_chat_sessions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  dify_app_id INT NOT NULL,
  dify_conversation_id VARCHAR(100) COMMENT 'Dify 端 conversation_id',
  title VARCHAR(200) COMMENT '自动摘要标题',
  message_count INT DEFAULT 0,
  is_active TINYINT(1) DEFAULT 1,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id),
  FOREIGN KEY (dify_app_id) REFERENCES dify_apps(id),
  INDEX idx_chat_user (user_id),
  INDEX idx_chat_app (dify_app_id)
) COMMENT 'AI 对话会话';

-- -------------------------------------------
-- 16. AI 对话消息表
-- -------------------------------------------
CREATE TABLE ai_chat_messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  session_id INT NOT NULL,
  role ENUM('user','assistant') NOT NULL,
  content TEXT NOT NULL,
  metadata JSON COMMENT 'Dify 返回的额外信息',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (session_id) REFERENCES ai_chat_sessions(id) ON DELETE CASCADE,
  INDEX idx_msg_session (session_id),
  INDEX idx_msg_created (created_at)
) COMMENT 'AI 对话消息';

-- -------------------------------------------
-- 17. AI 调用日志表
-- -------------------------------------------
CREATE TABLE ai_call_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  dify_app_id INT NOT NULL,
  user_id INT,
  session_id INT,
  input_params JSON,
  output_summary VARCHAR(500),
  tokens_used INT,
  latency_ms INT,
  status ENUM('success','error') NOT NULL,
  error_message TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (dify_app_id) REFERENCES dify_apps(id),
  INDEX idx_log_app (dify_app_id),
  INDEX idx_log_status (status),
  INDEX idx_log_created (created_at)
) COMMENT 'AI 调用日志';

-- -------------------------------------------
-- 18. 竞品数据表
-- -------------------------------------------
CREATE TABLE competitor_data (
  id INT AUTO_INCREMENT PRIMARY KEY,
  product_id INT NOT NULL,
  competitor_name VARCHAR(100) NOT NULL,
  competitor_brand VARCHAR(50),
  competitor_price DECIMAL(10,2),
  competitor_sales INT,
  competitor_rating DECIMAL(2,1),
  competitor_features TEXT,
  source_url VARCHAR(500),
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
  INDEX idx_comp_product (product_id)
) COMMENT '竞品数据';

-- -------------------------------------------
-- 19. 运营洞察报告表
-- -------------------------------------------
CREATE TABLE insight_reports (
  id INT AUTO_INCREMENT PRIMARY KEY,
  dify_app_id INT NOT NULL,
  user_id INT NOT NULL,
  date_range_start DATE NOT NULL,
  date_range_end DATE NOT NULL,
  content TEXT NOT NULL COMMENT 'AI 生成的洞察报告',
  metrics JSON COMMENT '计算指标快照',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (dify_app_id) REFERENCES dify_apps(id),
  FOREIGN KEY (user_id) REFERENCES users(id),
  INDEX idx_insight_user (user_id),
  INDEX idx_insight_date (date_range_start, date_range_end)
) COMMENT '运营洞察报告';

-- -------------------------------------------
-- 20. 评价总结缓存表
-- -------------------------------------------
CREATE TABLE review_summaries (
  id INT AUTO_INCREMENT PRIMARY KEY,
  product_id INT NOT NULL UNIQUE,
  content TEXT NOT NULL COMMENT 'AI 评价总结',
  keywords JSON COMMENT '关键词 + 情感',
  generated_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '用于 24h 过期',
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
) COMMENT '评价总结缓存(24h)';

-- -------------------------------------------
-- 21. 文案生成记录表
-- -------------------------------------------
CREATE TABLE copywriting_records (
  id INT AUTO_INCREMENT PRIMARY KEY,
  product_id INT NOT NULL,
  user_id INT NOT NULL,
  style ENUM('planting','professional','promo','minimal') NOT NULL,
  title_output VARCHAR(500),
  short_desc VARCHAR(500),
  detail_text TEXT,
  applied TINYINT(1) DEFAULT 0,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (product_id) REFERENCES products(id),
  FOREIGN KEY (user_id) REFERENCES users(id),
  INDEX idx_copy_product (product_id)
) COMMENT '文案生成记录';

-- -------------------------------------------
-- 22. 系统配置表
-- -------------------------------------------
CREATE TABLE system_configs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  config_key VARCHAR(50) NOT NULL UNIQUE,
  config_value TEXT NOT NULL,
  description VARCHAR(200),
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT '系统配置';
