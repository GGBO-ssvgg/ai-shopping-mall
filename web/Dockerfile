# ============================================
# 智选商城 · Nginx Dockerfile（多阶段构建）
# build context 需要设为项目根目录
# ============================================

# ===== 第一阶段：构建前端 =====
FROM node:22-alpine AS builder

WORKDIR /build

# 复制 package 文件并安装依赖
COPY web/package*.json ./
RUN npm ci

# 复制前端源码并构建
COPY web/ ./
RUN npm run build

# ===== 第二阶段：Nginx 托管 =====
FROM nginx:alpine

# 复制前端构建产物
COPY --from=builder /build/dist /usr/share/nginx/html

# 复制 Nginx 配置
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
