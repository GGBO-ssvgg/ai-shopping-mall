# 智选商城 AI 购物管理系统 v3.0

> 基于大模型智能体（Dify）的智能商城购物管理系统，支持 Docker 一键部署 + Cloudflare Tunnel 公网访问。

> **项目背景**：覆盖从需求分析、数据库设计、接口实现、前端页面到 Dify 智能体接入与容器化部署的全流程，完整落地一套可运行的电商系统。

## 项目简介

智选商城是一款集成了 AI 智能导购、智能客服、运营分析等功能的全栈电商管理系统。后端采用 FastAPI 网关模式，前端基于 Vue 3，AI 能力由 Dify 社区版提供，整体通过 Docker Compose 容器化部署。

**核心特色：**
- 🛒 完整电商功能：商品管理、购物车、订单、退款、客户管理
- 🤖 AI 智能导购：基于 Dify Chatflow 的多轮对话导购体验
- 📊 AI 运营分析：评价总结、文案生成、竞品分析、运营洞察（Workflow）
- 🐳 Docker 一键部署：6 个容器编排，一条命令启动
- 🌐 公网访问：集成 Cloudflare Tunnel，无需配置服务器即可公网访问

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Vite + Vue Router 4 + Pinia + Axios |
| 后端 | FastAPI 0.115（Python 3.13） |
| AI | Dify 社区版 OSS（Chatflow + Workflow） |
| 数据库 | MySQL 8.0 |
| 缓存 | Redis 7 |
| 文件存储 | MinIO |
| 部署 | Docker Compose + Nginx + Cloudflare Tunnel |

## 项目结构

```
ai-shopping-mall/
├── backend/                # FastAPI 后端
│   ├── app/
│   │   ├── api/           # 路由端点（65 个）
│   │   ├── models/        # SQLAlchemy 模型
│   │   ├── schemas/       # Pydantic 请求/响应模型
│   │   ├── services/      # 业务逻辑层
│   │   └── middleware/    # 中间件（CORS 等）
│   ├── Dockerfile
│   └── requirements.txt
├── web/                    # Vue 3 前端
│   ├── src/
│   │   ├── views/         # 页面组件（25 个）
│   │   ├── router/        # 路由配置
│   │   ├── stores/        # Pinia 状态管理
│   │   └── utils/         # 工具函数（axios 封装等）
│   ├── Dockerfile
│   └── package.json
├── docker/                 # Docker 配置
│   ├── nginx.conf          # Nginx 反向代理配置
│   └── minio-init.sh      # MinIO 初始化脚本
├── config/                 # 数据库脚本与配置
│   ├── schema.sql          # 数据库表结构
│   ├── seed.sql           # 初始种子数据
│   └── nginx-dify.conf    # Dify Nginx 反向代理配置参考
├── docs/                   # 技术设计文档（13 份）
│   ├── 01-产品需求文档.md
│   ├── 02-数据模型与类型规范.md
│   ├── 03-数据库设计文档.md
│   ├── ...
│   └── 13-开发操作手册.md
├── prototype/              # 第一版 HTML 原型
├── docker-compose.yml      # Docker 编排文件（6 个服务）
├── .env.example            # 环境变量示例
└── README.md
```

## 快速开始（Docker 部署）

### 环境要求

- Windows 10/11（推荐）或 macOS / Linux
- Docker Desktop 4.25+（需安装 WSL2，Windows 用户）
- Internet 连接（用于拉取 Docker 镜像和 Cloudflare Tunnel）

### 一键启动

```bash
# 1. 克隆项目
git clone https://github.com/GGBO-ssvgg/ai-shopping-mall.git
cd ai-shopping-mall

# 2. 配置环境变量（根据需要修改 backend/.env）
#    默认配置已适用于 Docker 部署，一般无需修改

# 3. 启动所有服务
docker compose -p zxmall up -d

# 4. 查看公网访问地址
docker logs zx-cloudflared 2>&1 | grep trycloudflare
# 输出示例：https://xxxx.trycloudflare.com
```

启动后访问输出的 Cloudflare Tunnel 地址即可，无需任何额外配置。

### 服务说明

| 服务 | 端口 | 说明 |
|------|------|------|
| nginx | 80 | 前端静态文件 + API 反向代理 |
| backend | 8000 | FastAPI 后端服务 |
| redis | 6379 | Redis 缓存 |
| minio | 9000/9001 | MinIO 文件存储（9001 为控制台） |
| cloudflared | - | Cloudflare Tunnel 公网代理 |

### 常用命令

```bash
# 停止所有服务
docker compose -p zxmall down

# 查看后端日志
docker logs zx-backend -f

# 进入后端容器
docker exec -it zx-backend /bin/bash

# 重启单个服务
docker compose -p zxmall restart backend
```

## 功能模块

### 用户端
- 商品浏览与搜索
- 商品详情与评价
- 购物车管理
- 订单创建与支付
- AI 智能导购对话
- AI 客服咨询

### 管理端
- Dashboard 数据概览
- 商品管理（CRUD + 图片上传）
- 订单管理（发货、退款处理）
- 客户管理
- AI 运营工具（评价总结、文案生成、竞品分析、运营洞察）

### AI 功能
- **智能导购 Agent**（Chatflow，SSE 流式输出）
- **智能客服 Agent**（Chatflow，多轮对话）
- **评价总结 Workflow**（批量分析用户评价）
- **文案生成 Workflow**（商品营销文案）
- **竞品分析 Workflow**（对比分析）
- **运营洞察 Workflow**（数据驱动建议）

## 文档索引

| 文档 | 内容 |
|------|------|
| `docs/01-产品需求文档.md` | 功能范围、角色与业务流程 |
| `docs/02-数据模型与类型规范.md` | 前后端统一的数据模型与字段类型 |
| `docs/03-数据库设计文档.md` | ER 图、26 张业务表结构说明 |
| `docs/04-API接口设计文档.md` | 全部 65 个接口规格 |
| `docs/05-AI智能体设计文档.md` | AI 导购、客服与运营分析的智能体设计 |
| `docs/06-前端架构设计文档.md` | 前端架构、25 个页面说明 |
| `docs/07-后端架构设计文档.md` | 分层结构、服务层与中间件设计 |
| `docs/08-前端API对接规格文档.md` | axios 封装、接口调用示例 |
| `docs/09-Dify部署与工作流配置.md` | Dify 部署与 Chatflow/Workflow 配置 |
| `docs/10-开发规范与约定文档.md` | 代码规范、Git 提交约定 |
| `docs/11-测试方案文档.md` | 测试范围、用例与验证方式 |
| `docs/12-部署与运维文档.md` | Docker 部署、运维与故障排查 |
| `docs/13-开发操作手册.md` | 本地开发启动步骤、常用命令 |

## 数据库配置

项目需要一个 MySQL 8 实例（本地或远程均可），首次运行前先建库并导入表结构与种子数据：

```bash
# 在 MySQL 中执行
CREATE DATABASE zx_mall CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
# 然后执行 config/schema.sql 和 config/seed.sql
```

连接信息填入 `docker-compose.yml` 的 backend 环境变量（或 `backend/.env`）。

## 环境变量

复制 `config/.env.example` 为 `backend/.env`（Docker 部署时直接改 `docker-compose.yml` 的 backend 环境变量即可），主要配置项：

```ini
# MySQL
DB_HOST=your-mysql-host
DB_PORT=3306
DB_USER=your_username
DB_PASSWORD=your-db-password
DB_NAME=zx_mall

# Dify（可选，未配置时自动降级）
DIFY_BASE_URL=https://your-dify-domain/v1
DIFY_API_KEY=app-xxxxxxxxxxxxxxxxxxxxxx
```

## 许可证

本项目为课程设计/演示项目，仅供学习交流使用。

## 联系人

- 项目作者：[your-name]
- GitHub：[your-github-url]
- 最后更新：2026-06-27
