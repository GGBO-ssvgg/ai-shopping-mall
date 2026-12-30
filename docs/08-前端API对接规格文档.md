# 智选商城 · 技术设计文档

> 基于大模型智能体的智能商城购物管理系统
>
> 技术栈：Vue 3 + Vite / FastAPI / MySQL 8.0 + Redis + MinIO
>
> AI：Dify 独立 VM（通过 FastAPI 代理）
>
> 版本：v3.0 | 更新日期：2026-06-27

---

# 第八章 前端 API 对接规格

> 本章定义了前端如何调用后端 API 的每一个细节——axios 配置、请求/响应格式、错误处理、SSE 流式消费。
> 前端开发者（或 AI）可以直接按本章示例生成所有 API 调用代码，无需在 04 和 06 之间来回切换。
>
> 所有数据类型引用 [02-数据模型与类型规范](02-数据模型与类型规范.md)，所有端点对应 [04-API接口设计文档](04-API接口设计文档.md)。

---

## 8.1 Axios 实例配置

### 8.1.1 基础封装：`web/src/api/client.js`

```javascript
// src/api/client.js
import axios from 'axios'

const client = axios.create({
  baseURL: '/api/v1',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

// ========== 请求拦截器：自动附加 Token ==========
client.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// ========== 响应拦截器：统一错误处理 + Token 刷新 ==========
let isRefreshing = false
let refreshQueue = []

client.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    // 401 → 尝试刷新 Token
    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        // 其他请求排队等刷新完成
        return new Promise((resolve, reject) => {
          refreshQueue.push({ resolve, reject })
        }).then((token) => {
          originalRequest.headers.Authorization = `Bearer ${token}`
          return client(originalRequest)
        })
      }

      originalRequest._retry = true
      isRefreshing = true

      try {
        const refreshToken = localStorage.getItem('refresh_token')
        const { data } = await axios.post(
          `${client.defaults.baseURL}/auth/refresh`,
          { refreshToken }
        )
        localStorage.setItem('access_token', data.data.accessToken)
        localStorage.setItem('refresh_token', data.data.refreshToken)

        refreshQueue.forEach(({ resolve }) => resolve(data.data.accessToken))
        refreshQueue = []

        originalRequest.headers.Authorization = `Bearer ${data.data.accessToken}`
        return client(originalRequest)
      } catch (refreshError) {
        refreshQueue.forEach(({ reject }) => reject(refreshError))
        refreshQueue = []
        localStorage.clear()
        window.location.href = '/#login'
        return Promise.reject(refreshError)
      } finally {
        isRefreshing = false
      }
    }

    return Promise.reject(error)
  }
)

export default client
```

### 8.1.2 响应格式约定

后端所有接口统一返回：

```typescript
// 成功
interface ApiResponse<T> {
  code: "SUCCESS"
  data: T
  message?: string
}

// 分页列表
interface ApiListResponse<T> {
  code: "SUCCESS"
  data: {
    items: T[]
    total: number
    page: number
    pageSize: number
  }
}

// 错误
interface ApiError {
  code: string          // e.g. "VALIDATION_ERROR", "NOT_FOUND", "CONFLICT"
  message: string
  detail: any | null
}
```

---

## 7.2 API 模块文件组织

```
web/src/api/
├── client.js          # axios 封装（上述）
├── auth.js            # 注册/登录/刷新
├── products.js        # 商品列表/详情/搜索
├── cart.js            # 购物车
├── orders.js          # 订单
├── refunds.js         # 退款/售后
├── favorites.js       # 收藏
├── users.js           # 用户信息/地址
├── upload.js          # 文件上传
├── tickets.js         # 工单
├── coupons.js         # v3.0 优惠券
├── ai.js              # Dify 代理（导购/客服/文案/评价/竞品/洞察）
├── admin.js           # 管理端（概览/商品管理/订单管理/客户/评价）
└── index.js           # 统一导出
```

---

## 7.3 各个模块的精确调用规范

> 以下每个函数标注了：**请求方法 + URL**、**请求体/参数类型**、**响应类型**、**是否需要登录**。

### 8.3.1 认证：`auth.js`

```javascript
// src/api/auth.js
import client from './client'

/**
 * 用户注册
 * POST /auth/register  (公开)
 */
export const register = (body) => client.post('/auth/register', body)
// body: { username: string, password: string, email?: string }
// response: { code: "SUCCESS", data: { id, username, role, accessToken, refreshToken } }

/**
 * 用户登录
 * POST /auth/login  (公开)
 */
export const login = (body) => client.post('/auth/login', body)
// body: { username: string, password: string }
// response: 同上 register

/**
 * 刷新 Token
 * POST /auth/refresh  (公开)
 */
export const refreshToken = (body) => client.post('/auth/refresh', body)
// body: { refreshToken: string }
// response: { code: "SUCCESS", data: { accessToken, refreshToken } }

/**
 * 获取当前用户信息
 * GET /auth/me  (需登录)
 */
export const getMe = () => client.get('/auth/me')
// response: { code: "SUCCESS", data: User }
```

### 8.3.2 商品：`products.js`

```javascript
// src/api/products.js
import client from './client'

/**
 * 商品列表（搜索/筛选/排序/分页）
 * GET /products  (公开)
 */
export const getProducts = (params) => client.get('/products', { params })
// params: {
//   keyword?: string,
//   categoryId?: number,
//   minPrice?: number,
//   maxPrice?: number,
//   sortBy?: string,       // "sales_count" | "price" | "rating" | "created_at"
//   sortOrder?: string,    // "asc" | "desc"
//   page?: number,
//   pageSize?: number,
// }
// response: ApiListResponse<Product>

/**
 * 商品详情
 * GET /products/:id  (公开)
 */
export const getProduct = (id) => client.get(`/products/${id}`)
// response: { code: "SUCCESS", data: Product }

/**
 * 分类列表
 * GET /products/categories  (公开)
 */
export const getCategories = () => client.get('/products/categories')
// response: { code: "SUCCESS", data: Category[] }
```

### 8.3.3 购物车：`cart.js`

```javascript
// src/api/cart.js
import client from './client'

/**
 * 获取购物车
 * GET /cart  (需登录)
 */
export const getCart = () => client.get('/cart')
// response: { code: "SUCCESS", data: { items: CartItem[], totalPrice: number } }

/**
 * 添加商品到购物车
 * POST /cart/items  (需登录)
 */
export const addToCart = (body) => client.post('/cart/items', body)
// body: { productId: number, quantity: number, spec?: string }
// response: { code: "SUCCESS", data: CartItem }

/**
 * 更新购物车商品数量
 * PATCH /cart/items/:id  (需登录)
 */
export const updateCartItem = (id, body) => client.patch(`/cart/items/${id}`, body)
// body: { quantity: number }

/**
 * 删除购物车商品
 * DELETE /cart/items/:id  (需登录)
 */
export const removeCartItem = (id) => client.delete(`/cart/items/${id}`)

/**
 * 清空购物车
 * DELETE /cart  (需登录)
 */
export const clearCart = () => client.delete('/cart')
```

### 8.3.4 订单：`orders.js`

```javascript
// src/api/orders.js
import client from './client'

/**
 * 创建订单（从购物车结算）
 * POST /orders  (需登录)
 */
export const createOrder = (body) => client.post('/orders', body)
// body: { cartItemIds: number[], addressId: number, couponCode?: string, note?: string }
// response: { code: "SUCCESS", data: Order }

/**
 * 订单列表
 * GET /orders  (需登录)
 */
export const getOrders = (params) => client.get('/orders', { params })
// params: { status?: string, page?: number, pageSize?: number }
// status: "pending_payment" | "paid" | "shipped" | "delivered" | "completed" | "cancelled"

/**
 * 订单详情
 * GET /orders/:id  (需登录)
 */
export const getOrder = (id) => client.get(`/orders/${id}`)

/**
 * 确认支付
 * POST /orders/:id/pay  (需登录)
 */
export const payOrder = (id, body) => client.post(`/orders/${id}/pay`, body)
// body: { paymentMethod: string }
// paymentMethod: "alipay" | "wechat" | "card"

/**
 * 取消订单
 * POST /orders/:id/cancel  (需登录)
 */
export const cancelOrder = (id) => client.post(`/orders/${id}/cancel`)

/**
 * 确认收货
 * POST /orders/:id/confirm  (需登录)
 */
export const confirmOrder = (id) => client.post(`/orders/${id}/confirm`)
```

### 8.3.5 退款售后：`refunds.js` — v3.0 更新（支持部分退）

```javascript
// src/api/refunds.js
import client from './client'

/**
 * 申请退款/售后 — v3.0：支持部分退（items 数组）
 * POST /refunds  (需登录)
 */
export const createRefund = (body) => client.post('/refunds', body)
// body: {
//   orderId: number,
//   reason: string,        // "quality" | "wrong" | "damaged" | "no_reason" | "other"
//   description: string,
//   images?: string[],     // 凭证图片（MinIO 路径数组）
//   items: [               // v3.0：要退的商品列表（可只退一部分）
//     { orderItemId: number, quantity: number }
//   ]
// }
// response: { code: "SUCCESS", data: { refundId, refundNo, status, refundAmount } }

/**
 * 退款详情
 * GET /refunds/:id  (需登录)
 */
export const getRefund = (id) => client.get(`/refunds/${id}`)
// response: { code: "SUCCESS", data: { ...refund, items: RefundItem[] } }

/**
 * 我的退款列表
 * GET /refunds  (需登录)
 */
export const getRefunds = (params) => client.get('/refunds', { params })
// params: { page?, pageSize?, status? }

/**
 * 取消退款申请（v3.0 新增）
 * POST /refunds/:id/cancel  (需登录，仅 pending 状态可取消)
 */
export const cancelRefund = (id) => client.post(`/refunds/${id}/cancel`)
```

### 8.3.6 收藏：`favorites.js`

```javascript
// src/api/favorites.js
import client from './client'

export const getFavorites = (params) => client.get('/favorites', { params })

export const addFavorite = (productId) => client.post('/favorites', { productId })

export const removeFavorite = (productId) => client.delete(`/favorites/${productId}`)

export const checkFavorite = (productId) => client.get(`/favorites/${productId}/check`)
// response: { code: "SUCCESS", data: { isFavorite: boolean } }
```

### 8.3.7 用户：`users.js`

```javascript
// src/api/users.js
import client from './client'

export const getProfile = () => client.get('/users/profile')

export const updateProfile = (body) => client.patch('/users/profile', body)

export const getAddresses = () => client.get('/users/addresses')

export const addAddress = (body) => client.post('/users/addresses', body)
// body: { name, phone, province, city, district, detail, isDefault }

export const updateAddress = (id, body) => client.patch(`/users/addresses/${id}`, body)

export const deleteAddress = (id) => client.delete(`/users/addresses/${id}`)
```

### 8.3.8 文件上传：`upload.js`

```javascript
// src/api/upload.js
import client from './client'

/**
 * 上传文件到 MinIO
 * POST /upload  (需登录)
 * Content-Type: multipart/form-data
 */
export const uploadFile = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return client.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
// response: { code: "SUCCESS", data: { url: string, path: string } }

/**
 * 批量上传
 * POST /upload/batch  (需登录)
 */
export const uploadFiles = (files) => {
  const formData = new FormData()
  files.forEach((file) => formData.append('files', file))
  return client.post('/upload/batch', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
```

### 8.3.9 工单：`tickets.js` — v3.0 更新

```javascript
// src/api/tickets.js
import client from './client'

export const createTicket = (body) => client.post('/tickets', body)
// body: { type: "refund"|"complaint"|"question"|"other", title, description, orderId? }

export const getTickets = (params) => client.get('/tickets', { params })

export const getTicket = (id) => client.get(`/tickets/${id}`)

// v3.0：工单消息
export const getTicketMessages = (ticketId) =>
  client.get(`/tickets/${ticketId}/messages`)
// response: { code: "SUCCESS", data: { items: TicketMessage[] } }

export const replyTicket = (id, content) =>
  client.post(`/tickets/${id}/reply`, { content })

// v3.0：满意度评价
export const rateTicket = (id, rating, comment) =>
  client.post(`/tickets/${id}/rate`, { rating, comment })
// rating: 1-5, comment: string（选填）
```

### 8.3.10 优惠券：`coupons.js`（v3.0 新增）

```javascript
// src/api/coupons.js
import client from './client'

// 我的优惠券列表
export const getMyCoupons = (params) => client.get('/coupons', { params })
// params: { page?, pageSize?, status?: "available"|"used"|"expired" }

// 获取结算时可用的优惠券
export const getUsableCoupons = (orderTotal) =>
  client.get('/coupons', { params: { usable: true, orderTotal } })
// response: { code: "SUCCESS", data: { items: Coupon[] } }

// 领取优惠券
export const claimCoupon = (couponId) => client.post(`/coupons/${couponId}/claim`)
```

---

## 7.4 AI 接口（Dify 代理）

### 8.4.1 流式 SSE 消费封装

前端消费 SSE 流的统一工具函数：

```javascript
// src/api/ai.js
import { ref } from 'vue'

/**
 * 通用 SSE 流式调用
 * @param {string} url - 完整的 API URL
 * @param {object} body - 请求体
 * @param {object} callbacks - { onMessage, onEnd, onError }
 * @returns {AbortController} 用于取消请求
 */
export function streamChat(url, body, callbacks = {}) {
  const controller = new AbortController()
  const token = localStorage.getItem('access_token')

  fetch(url, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${token}`,
    },
    body: JSON.stringify(body),
    signal: controller.signal,
  }).then(async (response) => {
    if (!response.ok) {
      const err = await response.json()
      callbacks.onError?.(new Error(err.message || '请求失败'))
      return
    }

    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    let buffer = ''

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''  // 保留不完整的行

      for (const line of lines) {
        if (line.startsWith('event: ')) {
          // v3.0：记录当前事件类型，下一行 data 解析时使用
          buffer = 'event:' + line.slice(7)
        } else if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6))
            // v3.0：根据 event 类型分发
            const eventType = buffer.startsWith('event:') ? buffer.slice(6) : 'message'
            buffer = ''

            if (eventType === 'product_card') {
              // v3.0：商品卡片事件 → 渲染卡片组件
              callbacks.onProductCard?.(data)
            } else {
              callbacks.onMessage?.(data)
            }

            if (eventType === 'message_end') {
              callbacks.onEnd?.(data)
            }
          } catch { /* 跳过解析失败的行 */ }
        }
      }
    }
  }).catch((err) => {
    if (err.name !== 'AbortError') {
      callbacks.onError?.(err)
    }
  })

  return controller
}
```

### 8.4.2 各 AI 功能调用

```javascript
// src/api/ai.js (续)
const AI_BASE = '/api/v1/ai'

// ========== 智能导购（Chatflow 流式） ==========
export const guideChat = (query, conversationId, callbacks) => {
  return streamChat(
    `${AI_BASE}/guide/chat`,
    { query, conversationId },
    callbacks
  )
}

// ========== 智能客服（Chatflow 流式） ==========
export const serviceChat = (query, conversationId, callbacks) => {
  return streamChat(
    `${AI_BASE}/service/chat`,
    { query, conversationId },
    callbacks
  )
}

// ========== 商品文案生成（Workflow 阻塞） ==========
export const generateCopywriting = (body) => {
  return client.post(`${AI_BASE}/copywriting/generate`, body)
}
// body: { productName, productDesc?, style?, keywords? }
// style: "professional" | "lively" | "minimalist" | "emotional"
// response: { code: "SUCCESS", data: { output: string, usage: object } }

// ========== 评价总结（Workflow 阻塞） ==========
export const summarizeReviews = (body) => {
  return client.post(`${AI_BASE}/reviews/summarize`, body)
}
// body: { productId, reviewIds?: number[] }
// response: { code: "SUCCESS", data: { summary: string, keywords: string[], sentiment: object } }

// ========== 竞品分析（Workflow 阻塞） ==========
export const analyzeCompetitors = (body) => {
  return client.post(`${AI_BASE}/competitor/analyze`, body)
}
// body: { productId, competitorNames?: string[] }
// response: { code: "SUCCESS", data: { analysis: string, comparison: object } }

// ========== 运营洞察（Workflow 阻塞） ==========
export const getOperationInsight = (body) => {
  return client.post(`${AI_BASE}/insight/generate`, body)
}
// body: { dateRange: { start, end }, metrics?: string[] }
// response: { code: "SUCCESS", data: { insight: string, charts: object } }

// ========== 对话历史 ==========
export const getConversations = (appType) => {
  return client.get(`${AI_BASE}/${appType}/conversations`)
}
export const getMessages = (appType, conversationId) => {
  return client.get(`${AI_BASE}/${appType}/messages`, {
    params: { conversationId }
  })
}
```

---

## 7.5 管理端接口

```javascript
// src/api/admin.js
import client from './client'

// ========== 经营概览 ==========
export const getDashboard = (params) => client.get('/admin/dashboard', { params })
// params: { dateRange?: { start, end } }
// response: { code: "SUCCESS", data: { revenue, orders, customers, products, chart: [] } }

// ========== 商品管理 ==========
export const adminGetProducts = (params) => client.get('/admin/products', { params })
export const adminCreateProduct = (body) => client.post('/admin/products', body)
export const adminUpdateProduct = (id, body) => client.put(`/admin/products/${id}`, body)
export const adminUpdateProductStatus = (id, status) =>
  client.patch(`/admin/products/${id}/status`, { status })

// ========== 订单管理 ==========
export const adminGetOrders = (params) => client.get('/admin/orders', { params })
export const adminGetOrder = (id) => client.get(`/admin/orders/${id}`)
export const adminUpdateOrderStatus = (id, body) =>
  client.patch(`/admin/orders/${id}/status`, body)
// body: { status: string, trackingNumber?: string, logisticsCompany?: string }

// ========== 客户管理 ==========
export const adminGetCustomers = (params) => client.get('/admin/customers', { params })
export const adminGetCustomer = (id) => client.get(`/admin/customers/${id}`)
// response: { code: "SUCCESS", data: { user: User, stats, persona, suggestions } }

// ========== 评价洞察 ==========
export const adminGetReviewStats = (params) => client.get('/admin/reviews/stats', { params })
```

---

## 7.6 Vue 组件中调用示例

### 8.6.1 普通请求（Pinia Action 中）

```javascript
// stores/cart.js
import { defineStore } from 'pinia'
import { getCart, addToCart, updateCartItem, removeCartItem } from '@/api/cart'

export const useCartStore = defineStore('cart', {
  state: () => ({
    items: [],
    totalPrice: 0,
    loading: false,
    error: null,
  }),

  actions: {
    async fetchCart() {
      this.loading = true
      this.error = null
      try {
        const { data } = await getCart()
        this.items = data.data.items
        this.totalPrice = data.data.totalPrice
      } catch (err) {
        this.error = err.response?.data?.message || '加载购物车失败'
      } finally {
        this.loading = false
      }
    },

    async addItem(productId, quantity, spec) {
      try {
        const { data } = await addToCart({ productId, quantity, spec })
        await this.fetchCart()  // 重新拉取完整购物车
        return data
      } catch (err) {
        throw new Error(err.response?.data?.message || '添加失败')
      }
    },

    async removeItem(id) {
      await removeCartItem(id)
      this.items = this.items.filter(item => item.id !== id)
      this.recalcTotal()
    },

    recalcTotal() {
      this.totalPrice = this.items.reduce(
        (sum, item) => sum + item.salePrice * item.quantity, 0
      )
    },
  },
})
```

### 8.6.2 SSE 流式调用（Composition API 中）— v3.0 更新

```vue
<!-- 智能导购 / 智能客服 组件中的使用 -->
<script setup>
import { ref, onUnmounted } from 'vue'
import { guideChat } from '@/api/ai'

const messages = ref([])
const productCards = ref([])   // v3.0：当前回复中的商品卡片
const isLoading = ref(false)
let abortController = null

async function sendMessage(query) {
  messages.value.push({ role: 'user', content: query })
  isLoading.value = true
  productCards.value = []

  // 追加一个空的 AI 消息用于流式填充
  const aiMsg = { role: 'assistant', content: '', productCards: [] }
  messages.value.push(aiMsg)

  abortController = guideChat(
    query,
    currentConversationId.value,
    {
      onMessage: (data) => {
        // v3.0：逐字追加文本
        aiMsg.content += data.answer || ''
      },
      onProductCard: (data) => {
        // v3.0：商品卡片 → 追加到消息的 productCards 数组
        aiMsg.productCards.push(data)
        productCards.value.push(data)
      },
      onEnd: (data) => {
        currentConversationId.value = data.conversationId || data.conversation_id
        isLoading.value = false
      },
      onError: (err) => {
        aiMsg.content = '抱歉，出了点问题，请稍后再试。'
        isLoading.value = false
      },
    }
  )

  // 清理
  onUnmounted(() => {
    abortController?.abort()
  })
}
</script>
```

---

## 7.7 Loading / Error / Empty 状态规范

每个页面必须处理以下四种状态：

| 状态 | 触发条件 | UI 表现 |
|------|---------|---------|
| **loading** | 请求发送后、响应到达前 | 骨架屏（Skeleton）或 Spinner |
| **error** | 请求失败（网络/4xx/5xx） | 错误提示 + "重试"按钮 |
| **empty** | 请求成功但数据为空 | "暂无数据"空态插图 + 引导操作 |
| **success** | 请求成功且有数据 | 正常展示 |

```vue
<template>
  <!-- 使用统一的 AsyncState 组件包装 -->
  <AsyncState :loading="loading" :error="error" :empty="items.length === 0" @retry="fetchData">
    <ProductList :items="items" />
  </AsyncState>
</template>
```

---

> **下一章**：[09-Dify部署与工作流配置](./09-Dify部署与工作流配置.md) — Dify 6 个应用的配置步骤（含 v3.0 AI 导购 product_card 事件说明）。
