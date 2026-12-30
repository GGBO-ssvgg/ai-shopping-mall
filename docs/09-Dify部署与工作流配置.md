# 智选商城 · 技术设计文档

> 基于大模型智能体的智能商城购物管理系统
>
> 技术栈：Vue 3 + Vite / FastAPI / MySQL 8.0 + Redis + MinIO
>
> AI 平台：Dify 社区版（独立 VM + 宝塔 Nginx 反向代理）
>
> 版本：v3.1 | 更新日期：2026-06-27

---

# 第九章 Dify 部署与工作流配置

> 本章定义 6 个 Dify 应用的具体配置——包括节点设计、输入输出 Schema、Prompt 模板、知识库配置。
> 按本章操作可直接在 Dify 控制台创建所有 AI 应用。所有设计引用第五章（[05-AI智能体设计文档](05-AI智能体设计文档.md)）。
>
> ⚠️ **部署架构**：Dify 运行在独立 VM（192.168.x.x）上，通过宝塔 Nginx 反向代理暴露 API。FastAPI 通过内网 HTTP 调用。工作流创建和调试在 VM 的 Dify 控制台进行。
>
> **v3.1 模型策略**：先用国产模型（DeepSeek V3 / Qwen-Max），后续可切换 GPT-4o-mini / Claude 3.5 Haiku。

---

## 9.1 前置准备

### 9.1.1 VM 环境与宝塔代理配置

**VM 服务器环境：**

| 项 | 说明 |
|----|------|
| 操作系统 | Linux (CentOS 7+ / Ubuntu 20.04+) |
| 宝塔面板 | 已安装，管理 Nginx + Docker |
| Dify | Docker Compose 部署于 VM |
| 内网 IP | 例 `192.168.1.100`（按实际修改） |

**宝塔 Nginx 反向代理配置：**

在宝塔面板 → 网站 → 添加站点（或修改已有站点配置），添加以下反向代理规则：

```nginx
# 宝塔 Nginx 站点配置 — Dify 反向代理
# 位置：宝塔面板 → 网站 → 站点名 → 配置文件

server {
    listen 8080;  # 或使用域名 + 80/443
    server_name 192.168.1.100;  # VM 内网 IP 或域名

    # Dify API（FastAPI 调用的入口）
    location /v1/ {
        proxy_pass http://127.0.0.1:5001/v1/;  # Dify API 容器端口
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;

        # SSE 流式必须关闭缓冲
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 3600s;
        proxy_send_timeout 3600s;
    }

    # Dify Web 控制台（创建工作流/调试用）
    location / {
        proxy_pass http://127.0.0.1:3000;    # Dify Web 容器端口
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

**配置生效：**

```bash
# 宝塔面板 → 网站 → 重载 Nginx
# 或命令行：
nginx -s reload
```

**验证代理是否通：**

```bash
# 在开发机上测试（替换为实际 VM IP）
curl http://192.168.1.100:8080/v1/parameters
# 预期返回 Dify 参数信息 JSON

# 浏览器访问 Dify 控制台
http://192.168.1.100:8080
```

### 9.1.2 Dify API Key 获取

1. 浏览器访问 `http://192.168.1.100:8080` → 登录 Dify
2. 右上角头像 → 设置 → API 访问
3. 创建 API Key（Service Account 类型，供 FastAPI 使用）
4. 将 Key 填入 FastAPI 的 `.env`：`DIFY_API_KEY=app-xxxxxxxxxxxxx`

### 9.1.3 发布工作流（API 访问）

Dify 应用创建完，要在"发布"页 → 点击"发布"按钮，才能通过 API 访问。

每个应用发布后会得到一个 **App ID**（API 密钥格式），填入 FastAPI `.env`：
- `DIFY_GUIDE_APP_ID` = 导购应用的 API 密钥
- `DIFY_SERVICE_APP_ID` = 客服应用的 API 密钥
- 以此类推...

### 9.1.4 知识库准备

> **v3.1 确认**：导购 Agent 使用 HTTP 调后端 API 获取商品数据，**不需要** `kb-products` 知识库。只需以下知识库：

| 知识库 ID | 名称 | 内容 | 格式 |
|-----------|------|------|------|
| kb-faq | 常见问题库 | 退换货政策、物流说明、支付问题、售后流程 | Q&A 对 |
| kb-competitor | 竞品参考库 | 行业报告、竞品价格区间（如果后续收集） | Markdown |

**知识库上传方式**：

1. Dify 控制台 → 知识库 → 创建知识库
2. 选择嵌入模型（推荐 `text-embedding-ada-002` 或 `bge-large-zh`）
3. 上传文档 → 自动分段 → 保存
4. 记下知识库 ID（在 API 调用时不需要，Dify 应用内绑定）

---

## 9.2 应用 1：智能导购（Chatflow）

### 9.2.1 基本信息

| 项 | 值 |
|----|-----|
| 类型 | **Chatflow** |
| 名称 | `智选导购助手` |
| 描述 | 理解用户需求，推荐商品，支持多轮对话逐步缩小范围 |
| 知识库 | 无（商品数据通过 HTTP API 实时查询） |
| LLM | DeepSeek V3 / Qwen-Max（后续可切 GPT-4o） |

### 9.2.2 节点流 — v3.1 精细化 6 分支

```
[开始]
  ↓
[LLM 节点: 意图识别]
  输入：用户 query
  输出：recommend | compare | ask_price | ask_detail | search | other
  ↓
[条件分支] — 6 路分流（全部通过 HTTP 调后端 API 获取数据）
  ├─ recommend → [HTTP: GET /internal/products/recommend?user_id={}]
  │    获取个性化推荐列表 → [LLM: 推荐回复 + 商品卡片]
  │
  ├─ compare → [HTTP: GET /internal/products/{id1}, GET /internal/products/{id2}]
  │    获取多商品详情 → [LLM: 对比分析 + 选购建议]
  │
  ├─ ask_price → [HTTP: GET /internal/products/search?keyword={}&sortBy=price]
  │    获取价格区间 → [LLM: 价格说明 + 优惠建议]
  │
  ├─ ask_detail → [HTTP: GET /internal/products/{id}]
  │    获取详细参数 → [LLM: 参数解读 + 使用场景]
  │
  ├─ search → [HTTP: GET /internal/products/search?keyword={}]
  │    关键词搜索结果 → [LLM: 搜索结果回复 + 商品卡片]
  │
  └─ other → [LLM: 闲聊回复]
       引导用户描述购物需求
  ↓
[结束] — 文本流 + product_card SSE 事件 → FastAPI → 前端
```

> **v3.1 关键变更**：
> - 商品数据全部通过 HTTP 调后端 API 实时获取，不使用知识库 RAG
> - 意图分支从 3 路扩展为 6 路精细化分流
> - 每个分支独立调用不同的后端 API，获得最精准的数据后再生成回复
> - AI 不执行加购，通过 product_card 事件返回商品数据，前端渲染卡片+按钮

### 9.2.3 核心 Prompt（LLM 节点: 推荐理由生成）— v3.1 更新

```
你是智选商城的智能导购助手。根据用户需求和后端返回的商品数据，为用户推荐最合适的商品。

## 商品数据（来自后端 API）
{{#商品API返回的数据#}}

## 用户需求
{{#sys.query#}}

## 要求
1. 推荐 2-3 款最匹配的商品
2. 每款商品提供：名称、价格、评分、推荐理由
3. 如果用户需求模糊，主动追问（预算区间、偏好品牌、使用场景）
4. 语气亲切专业，像懂行的导购朋友
5. 输出格式：先写一段简短的推荐引言，然后以 product_recommendation 事件输出结构化商品数据
   - product_recommendation 事件格式：{"products": [{"id": 1, "name": "...", "salePrice": 299, "mainImage": "...", "rating": 4.8, "reason": "..."}]}
   - FastAPI 会将此事件转换为 product_card SSE 事件，前端渲染商品卡片+加购按钮
6. 继续用自然语言收尾，可以追问帮助缩小范围
```

> **v3.1 关键变更**：商品数据由上游 HTTP 节点返回（非知识库检索），Prompt 中 {{#上下文#}} 替换为 {{#商品API返回的数据#}}。

### 9.2.4 意图识别 Prompt

```
你是一个电商导购助手。用户的查询是：{{#sys.query#}}

请判断用户意图，只返回以下之一（只返回标签，不要返回其他内容）：
- recommend: 用户想获得商品推荐（如"推荐个耳机""有什么好的蓝牙音箱"）
- compare: 用户想对比商品（如"这两款哪个好""A和B有什么区别"）
- ask_price: 用户想了解价格（如"多少钱""500以内的"）
- ask_detail: 用户想了解商品参数/详情（如"续航多久""支持快充吗"）
- search: 用户想搜索特定商品（如"索尼耳机""有XX吗"）
- other: 其他意图（闲聊、问候、感谢等）
```

### 9.2.4 对话变量

| 变量名 | 类型 | 说明 |
|--------|------|------|
| `user_preferences` | object | 累计的用户偏好（预算、品牌、品类等） |
| `recommended_ids` | array | 本次对话已推荐过的商品ID，避免重复 |

---

## 9.3 应用 2：智能客服（Chatflow）

### 9.3.1 基本信息

| 项 | 值 |
|----|-----|
| 类型 | **Chatflow** |
| 名称 | `智选客服助手` |
| 知识库 | `kb-faq` |
| LLM | 同上 |

### 9.3.2 节点流

```
[开始]
  ↓
[知识检索] ← kb-faq
  ↓
[LLM 节点: 问题分类]
  输出：{"category": "order"|"refund"|"product"|"account"|"other"}
  ↓
[条件分支]
  ├─ order → [HTTP 请求节点: 查询订单]
  │   调用 FastAPI 内部接口 GET /internal/orders/by-user?user_id={{user_id}}
  │   → [LLM 节点: 订单问题回复]
  │
  ├─ refund → [LLM 节点: 售后政策回复]
  │   结合 kb-faq + 退款政策 + 引导发起工单
  │
  ├─ product → [LLM 节点: 商品咨询回复]
  │
  └─ other → [LLM 节点: 转人工建议]
       引导用户提交工单或留下联系方式
  ↓
[结束]
```

### 9.3.3 转人工逻辑

当 LLM 判断问题复杂需要人工介入时，输出：

```json
{
  "need_human": true,
  "summary": "用户反馈...",
  "suggested_dept": "售后"
}
```

后端收到后自动创建 `tickets` 记录，状态 `pending`。

---

## 9.4 应用 3：商品文案生成（Workflow）

### 9.4.1 基本信息

| 项 | 值 |
|----|-----|
| 类型 | **Workflow** |
| 名称 | `智选文案生成器` |
| LLM | GPT-4o / 通义千问-Max |

### 9.4.2 输入变量

```json
{
  "product_name": "string（必填）",
  "product_desc": "string（商品描述要点）",
  "features": "string（卖点，逗号分隔）",
  "style": "string（professional | lively | minimalist | emotional）",
  "keywords": "string（SEO 关键词，逗号分隔）"
}
```

### 9.4.3 节点流

```
[开始] — 接收 inputs
  ↓
[条件分支] — 根据 style 选择 Prompt 模板
  ├─ professional → 专业化文案 Prompt
  ├─ lively → 活泼带货风格 Prompt
  ├─ minimalist → 极简高端风 Prompt
  └─ emotional → 情感故事风 Prompt
  ↓
[LLM 节点: 文案生成]
  ↓
[代码节点: 格式化输出]
  提取标题、正文、卖点列表、SEO 关键词
  ↓
[结束] — 输出 { title, body, highlights[], seoKeywords }
```

### 9.4.4 四种风格 Prompt

**professional**:
```
你是资深电商文案。为以下商品撰写专业、数据导向的产品文案。
商品：{{product_name}}
描述：{{product_desc}}
卖点：{{features}}
要求：
- 标题用数据说话（如"月销10000+"）
- 正文分"核心参数"、"适用场景"、"为什么选择我们"三段
- 植入关键词：{{keywords}}
- 语气专业、可信、不夸张
```

**lively**:
```
你是小红书风格带货文案写手。为以下商品写活泼、有网感的文案。
商品：{{product_name}}
描述：{{product_desc}}
卖点：{{features}}
要求：
- 标题带 emoji，吸引眼球
- 正文口语化，多用"姐妹们""绝绝子""闭眼入"等网络热词
- 突出使用场景和幸福感
- 植入关键词：{{keywords}}
```

**minimalist**:
```
你是高端品牌文案策划。为商品撰写极简、高级的文案。
商品：{{product_name}}
描述：{{product_desc}}
要求：
- 标题不超过 10 个字
- 正文极简，每句话都有分量
- 强调品质、工艺、设计理念
- 像 Apple 文案那样的克制感
```

**emotional**:
```
你是情感故事文案写手。为商品写一个能打动人的故事化文案。
商品：{{product_name}}
描述：{{product_desc}}
要求：
- 用一个使用场景的小故事开头
- 将商品融入情感表达
- 结尾引导下单
```

---

## 9.5 应用 4：评价总结（Workflow）

### 9.5.1 基本信息

| 项 | 值 |
|----|-----|
| 类型 | **Workflow** |
| 名称 | `智选评价洞察` |

### 9.5.2 输入变量

```json
{
  "product_name": "string",
  "reviews": "string（JSON 数组，每条含 rating + content + date）"
}
```

### 9.5.3 节点流

```
[开始]
  ↓
[代码节点: 数据预处理]
  计算：平均分、各星级占比、正面/负面比例
  ↓
[LLM 节点: 评价总结]
  输入：预处理统计数据 + 原始评价（最多 50 条）
  Prompt：总结优点 TOP3、缺点 TOP3、改进建议
  ↓
[代码节点: 提取关键词]
  Python 提取高频词，过滤停用词
  ↓
[结束] — 输出 { summary, pros[], cons[], keywords[], sentiment, ratingDistribution }
```

---

## 9.6 应用 5：竞品分析（Workflow）

### 9.6.1 基本信息

| 项 | 值 |
|----|-----|
| 类型 | **Workflow** |
| 名称 | `智选竞品分析` |

### 9.6.2 输入变量

```json
{
  "product_name": "string",
  "product_price": "number",
  "product_category": "string",
  "competitor_names": "string（逗号分隔，可选）"
}
```

### 9.6.3 节点流

```
[开始]
  ↓
[HTTP 请求节点: 获取商品数据]
  调用 FastAPI 内部接口，获取同类商品的价格分布
  GET /internal/products/competitor-analysis?category={{product_category}}
  ↓
[LLM 节点: 竞品分析]
  Prompt 包含：
  - 当前商品信息
  - 同类商品价格区间和均值
  - 市场定位建议
  - 差异化策略建议
  ↓
[结束] — 输出 { priceAnalysis, positioning, differentiation, risks, recommendations }
```

---

## 9.7 应用 6：运营洞察（Workflow）

### 9.7.1 基本信息

| 项 | 值 |
|----|-----|
| 类型 | **Workflow** |
| 名称 | `智选运营洞察` |

### 9.7.2 输入变量

```json
{
  "metrics": "string（JSON: {revenue, orders, customers, avgOrderValue, topProducts, ...}）",
  "date_range": "string（"2026-06-01 ~ 2026-06-26"）"
}
```

### 9.7.3 节点流

```
[开始]
  ↓
[代码节点: 趋势计算]
  环比/同比变化、增长率、异常检测
  ↓
[LLM 节点: 洞察生成]
  输入：指标数据 + 趋势
  ↓
[结束] — 输出 { keyFindings[], risks[], actions[], watchMetrics[] }
```

### 9.7.4 精细度

> **v3.1 确认**：精简为 2 个级别，降低工作流复杂度。

| 值 | 名称 | 输出内容 |
|----|------|---------|
| `summary` | 简报 | 核心指标 + TOP3 商品 + 一句话建议 |
| `comprehensive` | 综合报告 | 简报 + 各维度分析 + 异常预警 + 运营建议 |

### 9.7.5 Prompt（生成洞察）

```
你是电商运营分析师。基于以下数据生成运营洞察报告：

数据指标：{{metrics}}

要求：
1. 销售趋势概述（2-3 句）
2. 热销商品分析
3. 库存风险预警
4. 运营建议（至少 2 条可执行建议）
5. 使用 Markdown 格式，含标题层级
6. 总字数 300-500 字
```

---

## 9.8 Dify 应用配置 → FastAPI 对接表

| Dify 应用 | App ID 配置项 | FastAPI 调用方法 | 模式 |
|-----------|-------------|-----------------|------|
| 智选导购助手 | `DIFY_GUIDE_APP_ID` | `POST /api/v1/ai/guide/chat` | SSE 流式 |
| 智选客服助手 | `DIFY_SERVICE_APP_ID` | `POST /api/v1/ai/service/chat` | SSE 流式 |
| 智选文案生成器 | `DIFY_COPYWRITING_APP_ID` | `POST /api/v1/ai/copywriting/generate` | 阻塞 |
| 智选评价洞察 | `DIFY_REVIEW_APP_ID` | `POST /api/v1/ai/reviews/summarize` | 阻塞 |
| 智选竞品分析 | `DIFY_COMPETITOR_APP_ID` | `POST /api/v1/ai/competitor/analyze` | 阻塞 |
| 智选运营洞察 | `DIFY_INSIGHT_APP_ID` | `POST /api/v1/ai/insight/generate` | 阻塞 |

每个应用的 App ID 在 Dify 控制台"发布"页获取，填入 FastAPI `.env`。
FastAPI 通过 `DIFY_BASE_URL`（例 `http://192.168.1.100:8080/v1`）调用 VM 上的 Dify。

---

## 9.9 测试方法

### 9.9.1 Dify 控制台内调试

浏览器访问 `http://192.168.1.100:8080`，每个应用右上角"运行"按钮，可直接输入测试数据。

### 9.9.2 直连 Dify API 测试（验证代理）

```bash
# 在开发机上直接调 VM 的 Dify（验证宝塔代理是否通）
curl -X POST http://192.168.1.100:8080/v1/workflows/run \
  -H "Authorization: Bearer app-xxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "inputs": {"product_name": "测试商品", "style": "professional"},
    "response_mode": "blocking",
    "user": "test"
  }'
```

### 9.9.3 通过 FastAPI 代理测试（完整链路）

```bash
# 测试文案生成 Workflow（通过 FastAPI 代理）
curl -X POST http://localhost:8000/api/v1/ai/copywriting/generate \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "productName": "无线降噪耳机",
    "productDesc": "40dB主动降噪，续航30小时",
    "style": "lively",
    "keywords": ["降噪耳机", "蓝牙耳机", "学生党"]
  }'

# 测试导购 Chatflow（通过 FastAPI 代理 SSE 流式）
curl -X POST http://localhost:8000/api/v1/ai/guide/chat \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"query": "我想买一个适合跑步的耳机，预算500以内"}'
```

---

> **下一章**：[12-部署与运维文档](./12-部署与运维文档.md) — Docker 容器化部署方案（Redis/MinIO/Nginx/Cloudflare Tunnel）。
