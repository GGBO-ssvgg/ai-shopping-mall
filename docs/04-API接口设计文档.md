# 第四章 API 接口设计文档

> 所有字段命名以第二章为准（camelCase），所有数据模型以第二章为准。
>
> 版本：v3.0 | 更新日期：2026-06-27

---

## 4.1 API 设计规范

### 4.1.1 基础路径

```
Docker 部署（本地 + 公网）: /api/v1（Nginx 反向代理，前端同域无需跨域）
开发环境（Vite dev）:      http://localhost:8000/api/v1（Vite 代理 /api → 8000）
```

### 4.1.2 鉴权方式

所有接口（除注册/登录）需在请求头携带：

```
Authorization: Bearer <access_token>
```

- access_token 有效期 2 小时
- refresh_token 有效期 7 天，Redis 存储
- 用户角色通过 JWT payload 中的 `role` 字段判断

### 4.1.3 角色标识

| 标记 | 含义 |
|------|------|
| 🌐 | 公开接口（无需登录） |
| 🔒 | 需登录（任意角色） |
| 🔒🏪 | 需商家或管理员 |
| 🔒👑 | 仅管理员 |
| ⚡ | SSE 流式接口 |

### 4.1.4 端点总览（v3.0）

| 模块 | 端点数 | 说明 |
|------|--------|------|
| 认证 (`/auth`) | 6 | 注册/登录/刷新/个人信息/密码 |
| 用户 (`/user`) | 7 | 资料 + 地址 CRUD |
| 商品 (`/products`) | 3 | 列表/详情/评价 |
| 分类 (`/categories`) | 1 | 分类树 |
| 购物车 (`/cart`) | 6 | CRUD + 校验 |
| 收藏 (`/favorites`) | 3 | 收藏/取消/列表 |
| 优惠券 (`/coupons`) | 3 | 领取/列表（用户端） |
| 订单 (`/orders`) | 6 | 创建/支付/取消/确认/列表/详情 |
| 退款 (`/refunds`) | 3 | 申请/列表/详情 |
| 评价 (`/reviews`) | 2 | 发表/列表 |
| 工单 (`/tickets`) | 5 | 创建/列表/详情/消息/满意度 |
| AI (`/ai`) | 11 | SSE 对话 + Workflow + 会话管理 |
| 管理端 (`/admin`) | 28 | Dashboard/商品/订单/退款/客户/优惠券/工单 |
| 上传 (`/upload`) | 5 | MinIO 文件操作 |
| WebSocket (`/ws`) | 1 | 实时推送 |
| **合计** | **90** | |

---

## 4.2 认证接口

### `POST /auth/register` 🌐

注册新用户（默认角色 buyer）。username + password 方式，email 选填。

```
Request:
{
  "username": "zhangsan",
  "password": "mypassword123",
  "nickname": "张三",
  "email": "zhangsan@example.com"
}

Response (201):
{
  "code": 201,
  "message": "注册成功",
  "data": { "userId": 4, "username": "zhangsan" }
}
```

### `POST /auth/login` 🌐

```
Request:
{
  "username": "zhangsan",
  "password": "mypassword123"
}

Response:
{
  "code": 200,
  "message": "ok",
  "data": {
    "accessToken": "eyJhbG...",
    "refreshToken": "dGhpcyBp...",
    "expiresIn": 7200,
    "user": { "id": 4, "username": "zhangsan", "role": "buyer", ... }
  }
}
```

### `POST /auth/refresh` 🌐

```
Request:
{ "refreshToken": "dGhpcyBp..." }

Response:
{
  "code": 200,
  "data": { "accessToken": "eyJhbG...", "expiresIn": 7200 }
}
```

---

## 4.3 用户端接口

### `GET /user/profile` 🔒

获取当前用户信息。

### `PUT /user/profile` 🔒

```
Request:
{
  "nickname": "新昵称",
  "avatar": "avatars/4.jpg",
  "email": "new@example.com",
  "gender": "male",
  "phone": "13800138000"
}
```

### `PUT /user/password` 🔒

```
Request:
{ "oldPassword": "old", "newPassword": "new" }
```

### 地址管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/user/addresses` 🔒 | 地址列表 |
| `POST` | `/user/addresses` 🔒 | 新增地址 |
| `PUT` | `/user/addresses/{id}` 🔒 | 编辑地址 |
| `DELETE` | `/user/addresses/{id}` 🔒 | 删除地址 |
| `PUT` | `/user/addresses/{id}/default` 🔒 | 设为默认 |

---

## 4.4 商品接口

### `GET /products` 🌐

```
Query:
  keyword: string       # 搜索关键词 (FULLTEXT)
  categoryId: int       # 分类筛选
  sortBy: string        # price_asc | price_desc | sales | rating | newest
  minPrice: decimal
  maxPrice: decimal
  brand: string
  status: string        # 仅 on_sale（默认），管理端可查 draft/off_shelf
  pageNum: int (default 1)
  pageSize: int (default 20)

Response:
{
  "code": 200,
  "data": {
    "list": [{ "id":1, "name":"...", "mainImage":"...", "avgRating":4.5, ... }],
    "total": 150,
    "pageNum": 1,
    "pageSize": 20
  }
}
```

### `GET /products/{id}` 🌐

商品详情，含 SKU 列表、轮播图、AI 评价总结。

```
Response:
{
  "code": 200,
  "data": {
    "id": 1,
    "name": "智能手表 Pro",
    "brand": "BrandX",
    "categoryId": 6,
    "description": "...",
    "mainImage": "products/1/main.jpg",
    "images": ["products/1/carousel_1.jpg", "products/1/carousel_2.jpg"],
    "detailImages": ["products/1/detail_1.jpg"],
    "status": "on_sale",
    "tags": ["热卖", "性价比高"],
    "avgRating": 4.5,
    "reviewCount": 128,
    "salesCount": 1520,
    "skus": [{
      "id": 1,
      "specs": {"颜色":"黑色","尺寸":"42mm"},
      "currentPrice": 299.00,
      "originalPrice": 399.00,
      "stockQuantity": 50,
      "stockLevel": "ok",
      "image": "products/1/sku_1.jpg"
    }],
    "reviewSummary": {
      "content": "用户普遍好评...",
      "keywords": {"好评":["质量好","发货快"], "差评":["物流慢"]}
    }
  }
}
```

### `GET /categories` 🌐

商品分类树（两级嵌套）。

---

## 4.5 购物车接口

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/cart` 🔒 | 购物车列表（自动校验下架/库存） |
| `POST` | `/cart` 🔒 | 加入购物车 `{ "skuId":1, "quantity":1 }` |
| `PUT` | `/cart/{id}` 🔒 | 修改数量 `{ "quantity":3 }` |
| `DELETE` | `/cart/{id}` 🔒 | 删除商品 |
| `DELETE` | `/cart` 🔒 | 清空购物车 |
| `POST` | `/cart/check` 🔒 | 结算前校验（返回不可购买列表） |

---

## 4.6 收藏接口

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/favorites` 🔒 | 收藏列表（分页） |
| `POST` | `/favorites` 🔒 | 收藏 `{ "productId":1 }` |
| `DELETE` | `/favorites/{productId}` 🔒 | 取消收藏 |

---

## 4.7 优惠券接口（用户端）

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/coupons` 🔒 | 可领取优惠券列表 |
| `POST` | `/coupons/{id}/claim` 🔒 | 领取优惠券 |
| `GET` | `/coupons/my` 🔒 | 我的优惠券（按状态筛选） |

### `GET /coupons/my`

```
Query:
  status: string   # unused | used | expired（默认全部）

Response:
{
  "code": 200,
  "data": [
    {
      "id": 5,
      "couponId": 1,
      "name": "新人大礼包",
      "description": "满 100 减 20",
      "minAmount": 100.00,
      "discountAmount": 20.00,
      "status": "unused",
      "endDate": "2026-12-31",
      "createdAt": "2026-06-27T10:00:00"
    }
  ]
}
```

---

## 4.8 订单接口

### `POST /orders` 🔒

创建订单（从购物车选中项下单）。

```
Request:
{
  "cartItemIds": [10, 11, 12],
  "addressId": 5,
  "userCouponId": 3,         // 可选，使用的优惠券
  "remark": "请发顺丰"
}

Response (201):
{
  "code": 201,
  "data": {
    "orderId": 15,
    "orderNo": "ZM2026062700015",
    "totalAmount": 648.00,
    "discountAmount": 20.00,
    "paymentAmount": 628.00,
    "expireAt": "2026-06-27T16:45:00"
  }
}
```

### `GET /orders` 🔒

订单列表，按状态筛选。

```
Query:
  status: string  (pending|paid|shipped|delivered|completed|cancelled|refunding)
  pageNum: int
  pageSize: int
```

### `GET /orders/{id}` 🔒

订单详情，含每件商品的退款状态。

```
Response:
{
  "code": 200,
  "data": {
    "id": 15,
    "orderNo": "ZM2026062700015",
    "status": "paid",
    "totalAmount": 648.00,
    "discountAmount": 20.00,
    "paymentAmount": 628.00,
    "paymentMethod": "wechat",
    "shippingAddress": { ... },
    "contactPhone": "13800138000",
    "contactName": "张三",
    "items": [{
      "id": 32,
      "skuId": 3,
      "productName": "智能手表",
      "skuSpecs": {"颜色":"黑色","尺寸":"42mm"},
      "unitPrice": 299.00,
      "quantity": 1,
      "subtotal": 299.00,
      "productImage": "products/1/sku_3.jpg",
      "refundStatus": "none"        // none | refunding | refunded
    }],
    "shipping": null,              // paid 状态时为空，shipped 后有物流信息
    "paidAt": "2026-06-27T16:01:00",
    "expireAt": "2026-06-27T16:45:00",
    "createdAt": "2026-06-27T16:00:00"
  }
}
```

### `POST /orders/{id}/pay` 🔒

模拟支付。

```
Request:
{ "paymentMethod": "wechat" }    // wechat | alipay | bank
```

### `POST /orders/{id}/cancel` 🔒

取消订单（仅 pending 状态可取消）。自动释放库存 + 退还优惠券。

### `POST /orders/{id}/confirm` 🔒

确认收货（delivered → completed）。

---

## 4.9 退款/售后接口

### `POST /refunds` 🔒

申请退款（支持部分退）。

```
Request:
{
  "orderId": 15,
  "reason": "quality",
  "description": "收到商品有划痕",
  "items": [                      // 退哪些商品
    { "orderItemId": 32, "quantity": 1, "refundAmount": 299.00 },
    { "orderItemId": 33, "quantity": 1, "refundAmount": 299.00 }
  ]
}

Response (201):
{
  "code": 201,
  "message": "退款申请已提交",
  "data": {
    "refundId": 8,
    "refundNo": "RF2026062700008",
    "totalRefundAmount": 598.00,
    "status": "pending"
  }
}
```

> **业务规则**：
> - 仅 `paid` / `shipped` / `delivered` 状态可申请退款
> - 同一 order_item 不能重复退款（已 `refunding` 或 `refunded` 的不可再退）
> - 提交后 order_item 的 refund_status → `refunding`，订单状态若有退款则 → `refunding`

### `GET /refunds` 🔒

我的退款列表。

### `GET /refunds/{id}` 🔒

退款详情，含退款商品明细。

```
Response:
{
  "code": 200,
  "data": {
    "id": 8,
    "refundNo": "RF2026062700008",
    "orderId": 15,
    "orderNo": "ZM2026062700015",
    "reason": "quality",
    "description": "...",
    "totalRefundAmount": 598.00,
    "status": "pending",
    "items": [
      { "orderItemId": 32, "productName": "智能手表", "quantity": 1, "refundAmount": 299.00 },
      { "orderItemId": 33, "productName": "蓝牙耳机", "quantity": 1, "refundAmount": 299.00 }
    ],
    "createdAt": "2026-06-27T17:00:00"
  }
}
```

---

## 4.10 评价接口

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/reviews` 🔒 | 发表评价 |
| `GET` | `/products/{id}/reviews` 🌐 | 商品评价列表 |

---

## 4.11 工单接口（用户端）

| 方法 | 路径 | 说明 |
|------|------|------|
| `POST` | `/tickets` 🔒 | 创建工单 |
| `GET` | `/tickets` 🔒 | 我的工单列表 |
| `GET` | `/tickets/{id}` 🔒 | 工单详情（含消息列表） |
| `POST` | `/tickets/{id}/messages` 🔒 | 发送消息 |
| `POST` | `/tickets/{id}/satisfaction` 🔒 | 评价满意度（resolved 后可操作） |

### `POST /tickets`

```
Request:
{
  "title": "订单 ZM2026062700015 未收到货",
  "description": "物流显示已签收，但实际未收到包裹"
}

Response:
{
  "code": 201,
  "data": {
    "ticketId": 3,
    "ticketNo": "TK2026062700003",
    "status": "open"
  }
}
```

### `POST /tickets/{id}/messages`

```
Request:
{ "content": "请帮我查一下物流信息" }
```

### `POST /tickets/{id}/satisfaction`

```
Request:
{
  "rating": 4,
  "comment": "处理速度很快，满意"
}
```

---

## 4.12 管理端接口

全部需要 `role: merchant` 或 `admin`。

### 4.12.1 Dashboard

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/admin/dashboard` 🔒🏪 | 经营概览指标 |

### 4.12.2 商品管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/admin/products` 🔒🏪 | 商品列表（含草稿/下架/删除） |
| `POST` | `/admin/products` 🔒🏪 | 新增商品 |
| `PUT` | `/admin/products/{id}` 🔒🏪 | 编辑商品 |
| `PUT` | `/admin/products/{id}/status` 🔒🏪 | 修改状态 `{ "status":"on_sale" }` |
| `DELETE` | `/admin/products/{id}` 🔒🏪 | 软删除商品（status→deleted） |
| `POST` | `/admin/products/{id}/skus` 🔒🏪 | 新增 SKU |
| `PUT` | `/admin/skus/{id}` 🔒🏪 | 编辑 SKU（含库存） |
| `PUT` | `/admin/skus/{id}/stock` 🔒🏪 | 快速改库存 `{ "stockQuantity":100 }` |

> **status 枚举**：`draft` (草稿) → `on_sale` (上架) → `off_shelf` (下架) → `deleted` (软删除)

### 4.12.3 订单管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/admin/orders` 🔒🏪 | 订单列表（支持更多筛选维度） |
| `GET` | `/admin/orders/{id}` 🔒🏪 | 订单详情 |
| `POST` | `/admin/orders/{id}/ship` 🔒🏪 | 发货 `{ "carrier":"顺丰","trackingNo":"SF123456" }` |

### 4.12.4 退款审核

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/admin/refunds` 🔒🏪 | 退款申请列表 |
| `GET` | `/admin/refunds/{id}` 🔒🏪 | 退款详情（含退款商品明细） |
| `POST` | `/admin/refunds/{id}/approve` 🔒🏪 | 同意退款 |
| `POST` | `/admin/refunds/{id}/reject` 🔒🏪 | 拒绝退款 `{ "rejectReason":"不符合条件" }` |
| `POST` | `/admin/refunds/{id}/complete` 🔒🏪 | 确认退款完成（恢复库存、标记 order_item refunded） |

> 退款完成时回写：`order_items.refund_status → refunded`；若全部 item 已退款则 `orders.status → refunding`。

### 4.12.5 客户管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/admin/customers` 🔒🏪 | 客户列表 |
| `GET` | `/admin/customers/{id}` 🔒🏪 | 客户详情（含 AI 画像） |

### 4.12.6 优惠券管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/admin/coupons` 🔒🏪 | 优惠券列表 |
| `POST` | `/admin/coupons` 🔒🏪 | 创建优惠券 |
| `PUT` | `/admin/coupons/{id}` 🔒🏪 | 编辑优惠券 |
| `PUT` | `/admin/coupons/{id}/status` 🔒🏪 | 启用/停用 |

### 4.12.7 工单管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/admin/tickets` 🔒🏪 | 工单列表（按状态/指派人筛选） |
| `GET` | `/admin/tickets/{id}` 🔒🏪 | 工单详情（含全部消息） |
| `PUT` | `/admin/tickets/{id}/assign` 🔒🏪 | 指派给某人 |
| `POST` | `/admin/tickets/{id}/messages` 🔒🏪 | 回复消息 |
| `PUT` | `/admin/tickets/{id}/resolve` 🔒🏪 | 标记已解决 `{ "resolution":"已处理" }` |
| `PUT` | `/admin/tickets/{id}/close` 🔒🏪 | 关闭工单 |

---

## 4.13 Dify 代理接口（AI 功能）

> 前端所有 AI 调用统一走 FastAPI 代理。后端负责拼接 Dify API Key + X-App-Id + 用户会话管理。

### 4.13.1 智能导购对话 ⚡

### `POST /ai/chat/guide` 🔒

流式 SSE 响应，代理到 Dify Chatflow。

```
Request:
{
  "sessionId": 5,           // 可选，新会话为空
  "message": "帮我推荐一款适合送女朋友的礼物，预算500以内"
}

SSE Response:
event: message
data: {"type":"agent_message","content":"为您推荐","sessionId":5}

event: message
data: {"type":"agent_message","content":"以下商品：","sessionId":5}

// v3.0 新增：结构化商品卡片事件
event: product_card
data: {
  "type":"product_card",
  "sessionId":5,
  "product": {
    "productId": 123,
    "productName": "XX 蓝牙耳机",
    "mainImage": "products/123/main.jpg",
    "currentPrice": 299.00,
    "originalPrice": 399.00,
    "avgRating": 4.8,
    "salesCount": 1520
  },
  "reason": "这款耳机续航长达 30 小时，支持主动降噪，送礼非常体面"
}

event: message_end
data: {"type":"message_end","sessionId":5,"metadata":{"tokens":320}}
```

> **`product_card` 事件处理**：前端解析后渲染商品卡片组件（含图片、价格、评分），并在卡片下方显示 AI 推荐理由文本。卡片上提供「加入购物车」按钮，点击后调用 `POST /cart`。

### 4.13.2 智能客服对话 ⚡

### `POST /ai/chat/customer` 🔒

同导购，代理到 `customer_agent` Chatflow。

转人工判断：Dify Chatflow 内部 LLM 节点处理，当返回 `[TRANSFER_TO_HUMAN]` 标记时，FastAPI 自动创建工单并关联 `chat_session_id`。

### 4.13.3 管理端运营对话 ⚡

### `POST /ai/chat/operation` 🔒🏪

代理到运营助手 Chatflow。

### 4.13.4 商品文案生成

### `POST /ai/copywriting` 🔒🏪

代理到 Dify Workflow。

```
Request:
{
  "productId": 1,
  "style": "planting"    // planting | professional | promo | minimal
}

Response:
{
  "code": 200,
  "data": {
    "recordId": 7,
    "title": "男朋友收到后哭了...",
    "shortDesc": "这款 XX 真的好用到让人感动！",
    "detailText": "# 产品详情\n\n## 为什么选择我们\n..."
  }
}
```

### 4.13.5 评价分析

### `POST /ai/review-summary/{productId}` 🔒🏪

缓存逻辑：先查 Redis → 再查 `review_summaries` 表（24h） → 都无则调 Dify Workflow。

### 4.13.6 竞品分析

### `POST /ai/competitor/{productId}` 🔒🏪

### 4.13.7 运营洞察

### `POST /ai/insight` 🔒🏪

```
Request:
{
  "dateRangeStart": "2026-06-19",
  "dateRangeEnd": "2026-06-26"
}
```

### 4.13.8 AI 会话管理

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/ai/sessions` 🔒 | 当前用户的 AI 对话会话列表 |
| `GET` | `/ai/sessions/{id}/messages` 🔒 | 某会话的消息历史 |
| `DELETE` | `/ai/sessions/{id}` 🔒 | 删除会话 |

---

## 4.14 文件上传接口

### `POST /upload` 🔒

上传文件至 MinIO。

```
Request: multipart/form-data
  file: (binary)
  type: string   // "avatar" | "product" | "review"

Response:
{
  "code": 200,
  "data": {
    "url": "products/1/main.jpg",
    "fullUrl": "http://localhost:9000/zx-mall/products/1/main.jpg"
  }
}
```

**安全限制：** 文件类型白名单 jpg/jpeg/png/gif/webp，最大 5MB，文件名随机化。

---

## 4.15 WebSocket 实时推送

| 端点 | 说明 |
|------|------|
| `wss://域名/ws?token={jwt}` | 公网推送 |
| `ws://localhost/ws?token={jwt}` | 本地推送 |

**推送消息类型：**
- `order_status` — 订单状态变更
- `payment_timeout` — 支付超时提醒
- `stock_alert` — 库存预警

---

## 4.16 系统配置接口

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/admin/configs` 🔒👑 | 配置列表 |
| `PUT` | `/admin/configs/{key}` 🔒👑 | 更新配置 |

---

## 4.17 错误码定义

| HTTP 状态码 | code | 含义 |
|-------------|------|------|
| 400 | 400 | 请求参数错误 |
| 401 | 401 | 未登录 / Token 过期 |
| 403 | 403 | 权限不足 |
| 404 | 404 | 资源不存在 |
| 409 | 409 | 冲突（重复收藏/重复领取优惠券） |
| 422 | 422 | 业务校验失败（库存不足/优惠券不满足条件/已退款过） |
| 500 | 500 | 服务器内部错误 |
| 502 | 502 | Dify 调用失败 |

---

## 4.18 变更记录（v3.0）

| 变更项 | 说明 |
|--------|------|
| 退款接口 | `POST /refunds` 请求体改为 `items` 数组，支持按 order_item 部分退款 |
| 订单详情 | 新增 `items[].refundStatus` 字段，每件商品独立退款状态 |
| 优惠券 | 新增用户端 3 个接口 + 管理端 4 个接口 |
| 工单 | 新增消息收发、满意度评价接口 |
| 商品状态 | `isOnSale` boolean → `status` 枚举（draft/on_sale/off_shelf/deleted） |
| 商品图片 | 新增 `images` 字段（轮播图数组） |
| SSE | 新增 `product_card` 事件类型，AI 导购返回结构化商品卡片 |
| 端点总数 | 65 → 90（+优惠券/工单消息/满意度/部分退等） |

---

> **下一章** → [05-AI 智能体设计文档](05-AI智能体设计文档.md)
