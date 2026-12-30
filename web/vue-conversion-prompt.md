# 原型转 Vue 项目 · 提示词

> 直接复制下方提示词，粘贴到新对话中使用。

---

## 提示词正文

```
请将当前目录下的 HTML/CSS/JS 原型项目转换为标准的 Vue 3 + Vite 工程，要求页面内容和视觉效果与原型完全一致。

### 一、技术栈

- Vue 3（`<script setup>` 语法）
- Vite 构建
- Vue Router 4（路由管理）
- Pinia（状态管理）
- 样式：保留原型 CSS，按组件拆分为局部样式（`<style scoped>`）+ 全局样式文件

### 二、原型概览（共 18 个页面/面板）

#### 用户端页面（11 个路由）
| 路由 path | 页面 | 原型 ID |
|-----------|------|---------|
| / | 首页 | page-home |
| /products | 商品列表 | page-products |
| /detail/:id? | 商品详情 | page-detail |
| /cart | 购物车 | page-cart |
| /orders | 我的订单 | page-orders |
| /order-detail/:id? | 订单详情 | page-order-detail |
| /pay | 支付页 | page-pay |
| /pay-success | 支付成功 | page-pay-success |
| /profile | 个人中心 | page-profile |
| /profile/:tab | 个人中心（带 tab 参数） | page-profile 子标签 |
| /login | 登录注册 | page-login |

#### 商家后台（嵌套路由，7 个子面板）
| 路由 path | 页面 | 原型 ID |
|-----------|------|---------|
| /admin | 经营概览 | adminDashboard |
| /admin/products | 商品管理 | adminProducts |
| /admin/orders | 订单管理 | adminOrdersAdmin |
| /admin/customers | 客户管理 | adminCustomers |
| /admin/ai | AI 运营助手 | adminAI |
| /admin/copywriting | 商品文案生成 | adminCopywriting |
| /admin/reviews | AI 评价洞察 | adminReviews |

### 三、目标目录结构

```
src/
├── main.js                          # 入口：挂载 router + pinia
├── App.vue                          # 根组件（<router-view> + 全局布局）
├── assets/
│   └── styles/
│       ├── variables.css            # :root CSS 变量（从原型 styles.css 提取）
│       ├── global.css               # 全局重置 + body + 通用工具类
│       └── readability.css          # 可读性增强（从原型复制）
├── router/
│   └── index.js                     # 路由表（含用户端 + 商家后台嵌套路由）
├── stores/
│   ├── product.js                   # 商品列表数据 + renderProducts 逻辑
│   ├── cart.js                      # 购物车状态（选中、数量、优惠券、结算）
│   ├── order.js                     # 订单列表 + 订单详情 + 物流时间轴
│   ├── user.js                      # 用户信息、收藏、地址、设置
│   ├── ai.js                        # AI 对话 drawer 状态 + 消息列表 + sendChat
│   └── admin.js                     # 商家后台数据（指标、商品表、客户、评价）
├── views/
│   ├── user/                        # 用户端页面
│   │   ├── HomeView.vue
│   │   ├── ProductsView.vue
│   │   ├── DetailView.vue
│   │   ├── CartView.vue
│   │   ├── OrdersView.vue
│   │   ├── OrderDetailView.vue
│   │   ├── PayView.vue
│   │   ├── PaySuccessView.vue
│   │   ├── ProfileView.vue
│   │   └── LoginView.vue
│   └── admin/                       # 商家后台页面
│       ├── DashboardView.vue
│       ├── ProductsView.vue
│       ├── OrdersView.vue
│       ├── CustomersView.vue
│       ├── AIView.vue
│       ├── CopywritingView.vue
│       └── ReviewsView.vue
├── components/
│   ├── layout/
│   │   ├── AppHeader.vue            # 顶部导航栏（logo + 搜索 + nav-link）
│   │   ├── AppFooter.vue            # 底部信息
│   │   └── AdminLayout.vue          # 商家后台框架（侧边栏 + <router-view>）
│   ├── user/
│   │   ├── ProductCard.vue          # 商品卡片（原型 .product-card）
│   │   ├── ProductVisual.vue        # 商品图区域（tone + badge + fav + symbol）
│   │   ├── CategoryNav.vue          # 首页分类导航
│   │   ├── AIBanner.vue             # 首页 AI Banner
│   │   ├── CartItem.vue             # 购物车商品行
│   │   ├── OrderCard.vue            # 订单列表卡片
│   │   ├── LogisticsTimeline.vue    # 物流时间轴
│   │   ├── PayCountdown.vue         # 支付倒计时
│   │   └── ProfileTabs.vue          # 个人中心标签切换
│   ├── admin/
│   │   ├── StatCard.vue             # 经营指标卡片
│   │   ├── SalesChart.vue           # 销售折线图（纯 CSS/SVG 实现）
│   │   ├── ProductTable.vue         # 商品管理表格
│   │   ├── OrderTable.vue           # 订单管理表格
│   │   ├── CustomerCard.vue         # 客户画像卡片
│   │   ├── AIChatPanel.vue          # AI 对话面板（admin 侧）
│   │   ├── CopywritingGenerator.vue # 文案生成器（4 风格）
│   │   ├── ReviewSummary.vue        # 评价评分分布
│   │   └── KeywordCloud.vue         # 关键词云
│   └── common/
│       ├── AIDrawer.vue             # 全局 AI 抽屉（从底部滑出）
│       ├── Toast.vue                # 全局提示
│       └── Backdrop.vue             # 遮罩层
└── data/
    └── mock.js                      # 原型 app.js 中的 products 数组等静态数据
```

### 四、转换规则（严格遵守）

#### 1. 页面 → View 组件
- 原型中每个 `id="page-xxx"` 的 `<section class="page">` → 对应的 `XxxView.vue`
- 页面切换逻辑 `navigate(name)` → `<router-link>` 或 `router.push()`
- `history.replaceState` → Vue Router 自动处理

#### 2. 商家后台 → 嵌套路由
- `page-admin` 整体 → `AdminLayout.vue`（含侧边栏）
- `switchAdminTab(tab)` → `router.push('/admin/xxx')`
- 7 个 `.admin-content` 面板 → 7 个 admin View 组件，作为 `AdminLayout` 的子路由

#### 3. 数据 → Pinia Store
- `app.js` 中的 `products` 数组 → `stores/product.js` 的 state
- `renderProducts(target, items)` → 各 View 中 `v-for` 渲染 `<ProductCard>`
- 购物车选中/数量/优惠券逻辑 → `stores/cart.js`
- AI drawer 的 `openAI/closeAI/sendChat` → `stores/ai.js` + `AIDrawer.vue`
- `showToast(msg)` → Pinia action + `<Toast>` 组件

#### 4. 重复 UI → 子组件
- 商品卡片（首页推荐、列表、收藏 3 处复用）→ `ProductCard.vue`
- 表格（商品管理、订单管理）→ `ProductTable.vue` / `OrderTable.vue`
- 标签切换（个人中心 5 个 tab）→ `ProfileTabs.vue` + 路由参数
- AI 对话面板（用户端 drawer + admin 侧面板）→ 共享 `ai.js` store

#### 5. 样式拆分
- `:root { --xxx }` → `assets/styles/variables.css`
- `* { box-sizing }` + `body { }` + 通用类（`.hidden`、`.page`）→ `global.css`
- 组件专属样式 → 各 `.vue` 文件的 `<style scoped>`
- `readability.css` → 原样复制到 `assets/styles/readability.css`
- **所有 CSS 变量值、颜色、圆角、阴影、间距必须与原型完全一致**

#### 6. 交互行为映射
| 原型行为 | Vue 实现 |
|---------|---------|
| `data-nav="home"` 点击跳转 | `<router-link to="/">` |
| `data-add-cart` 加入购物车 | `@click="cart.addItem(product)"` |
| `data-open-ai` 打开 AI 抽屉 | `@click="ai.open()"` |
| `data-prompt="xxx"` 填充提示词 | `v-model` 绑定 + `ai.open(prompt)` |
| `data-chat-prompt` 快捷提问 | `@click="ai.sendQuick(prompt)"` |
| `.product-card` 点击进详情 | `@click="router.push('/detail/' + id)"` |
| 支付倒计时 | `PayView.vue` 中 `setInterval` + `onUnmounted` 清理 |
| `switchAdminTab` | `router.push` 到对应子路由 |
| `switchProfileTab` | `router.push('/profile/' + tab)` 或子路由 |

### 五、执行步骤

1. **创建 Vite + Vue 3 工程**：初始化 `package.json`、`vite.config.js`、`index.html` 入口
2. **搭建骨架**：`main.js` 挂载 router + pinia；`App.vue` 放 `<router-view>`；建立目录结构
3. **迁移样式**：拆分 `styles.css` → `variables.css` + `global.css` + 各组件 scoped 样式；复制 `readability.css`
4. **迁移数据**：`app.js` 中的静态数据 → `data/mock.js` + Pinia stores
5. **构建布局组件**：`AppHeader`、`AppFooter`、`AdminLayout`
6. **逐页转换**（按原型 HTML 顺序）：
   - 用户端 11 个页面：HomeView → ProductsView → DetailView → ... → LoginView
   - 商家后台 7 个面板：DashboardView → ... → ReviewsView
7. **提取公共组件**：转换过程中将重复结构提取为 `components/` 下的子组件
8. **连通路由**：配置 `router/index.js`，确保所有跳转可用
9. **验证一致性**：逐页对比原型，确保内容、布局、交互完全一致

### 六、关键约束

- **视觉零偏差**：所有颜色值、字体、圆角、阴影、间距必须与原型 CSS 完全一致，不得"优化"或"美化"
- **内容零丢失**：原型中所有文案、数据、图标符号（◖◗ ◒ ◉ 等）必须保留
- **交互全覆盖**：原型中所有点击事件、状态切换都要有对应实现
- **组件粒度合理**：不要把整个页面塞进一个文件，也不要过度拆分（一个卡片一个组件即可，不要按钮也拆）
- **Pinia store 不要放 UI 逻辑**：store 只管数据，DOM 操作全在组件里
- **保持原型中的中文注释风格**

### 七、原型文件参考

原始原型文件在项目根目录：
- `index.html` — 所有页面的 HTML 结构（755 行）
- `styles.css` — 全部样式（2386 行）
- `app.js` — 数据 + 交互逻辑（492 行）
- `readability.css` — 可读性增强（84 行）

转换时请逐文件对照，确保无遗漏。
```

---

## 使用说明

1. **新开一个对话**（或在本对话中），将上面的提示词粘贴进去
2. 提示词已包含原型的完整页面清单、目录结构、转换规则，AI 会按步骤执行
3. 如果工程量大，可以分批执行：先说"执行步骤 1-5"（骨架 + 样式 + 数据 + 布局），再说"执行步骤 6-7"（逐页转换），最后"执行步骤 8-9"（路由 + 验证）

## 分批执行建议（如果一次性转换太多）

| 批次 | 范围 | 预计文件数 |
|------|------|-----------|
| 第 1 批 | 步骤 1-4：工程骨架 + 样式迁移 + 数据迁移 | ~15 个文件 |
| 第 2 批 | 步骤 5-6 用户端：布局组件 + 11 个用户页面 | ~15 个文件 |
| 第 3 批 | 步骤 6 商家端：7 个后台页面 + 后台组件 | ~12 个文件 |
| 第 4 批 | 步骤 7-9：公共组件 + 路由连通 + 验证 | ~8 个文件 |
