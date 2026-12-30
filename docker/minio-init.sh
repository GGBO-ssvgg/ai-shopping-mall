#!/bin/sh
# ============================================
# 智选商城 · MinIO 初始化脚本
# 创建 bucket 并设置公开读取策略
# ============================================

set -e

# 等待 MinIO 就绪
echo "⏳ 等待 MinIO 启动..."
until mc alias set myminio http://minio:9000 minioadmin minioadmin; do
    echo "  MinIO 未就绪，2 秒后重试..."
    sleep 2
done

echo "✅ MinIO 已连接"

# 创建 bucket（如果不存在）
mc mb --ignore-existing myminio/zx-mall
echo "✅ Bucket zx-mall 已创建"

# 设置公开读取策略（允许匿名读取文件）
mc anonymous set download myminio/zx-mall
echo "✅ Bucket zx-mall 已设置为公开读取"

echo "🎉 MinIO 初始化完成"
