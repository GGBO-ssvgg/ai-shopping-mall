"""
智选商城 · FastAPI 应用入口
Docker 启动：docker compose -p zxmall up -d
本地启动：uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from database import engine, Base, check_mysql_health
from config import get_settings
from app.middleware.cors import setup_cors
from app.middleware.error_handler import setup_error_handlers
from app.api.router import api_router
from app.api.ws import register_websocket

# 确保所有 ORM 模型已在 Base.metadata 中注册（必须在 create_all 之前导入）
# noqa: E402 (import not at top) + F401 (imported but unused) — 需要触发模型注册的副作用
import app.models  # noqa: E402, F401

settings = get_settings()

# ===== 日志 =====
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


# ===== 生命周期 =====

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭时的生命周期管理。"""
    # 启动时：创建所有数据库表（开发环境）
    if settings.DEBUG:
        try:
            logger.info("🔧 DEBUG 模式 — 自动创建/更新数据库表")
            Base.metadata.create_all(bind=engine)
        except Exception as e:
            logger.warning(f"⚠️ 数据库建表失败（可能 MySQL 未就绪）: {e}")

    logger.info(f"✅ {settings.APP_NAME} 启动完成")
    logger.info(f"   MySQL: {settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")
    logger.info(f"   Redis: {settings.REDIS_HOST}:{settings.REDIS_PORT}")

    yield

    # 关闭时：清理资源
    logger.info("🛑 应用关闭")


# ===== 创建 App =====

app = FastAPI(
    title=settings.APP_NAME,
    version="3.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

# 注册中间件
setup_cors(app)
setup_error_handlers(app)

# 注册路由
app.include_router(api_router)
register_websocket(app)  # WebSocket 端点


# ===== 健康检查 =====

@app.get("/health", tags=["系统"])
def health_check():
    """健康检查端点，返回 MySQL / Redis / MinIO / Dify 四灯状态。"""
    status = {
        "app": settings.APP_NAME,
        "version": "3.0.0",
    }

    # MySQL
    status["mysql"] = check_mysql_health()

    # Redis
    try:
        import redis
        r = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD or None,
            db=settings.REDIS_DB,
            socket_connect_timeout=2,
        )
        r.ping()
        status["redis"] = {"status": "up", "host": settings.REDIS_HOST}
        r.close()
    except Exception as e:
        status["redis"] = {"status": "down", "error": str(e)}

    # MinIO
    try:
        from minio import Minio
        client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        client.list_buckets()
        status["minio"] = {"status": "up", "endpoint": settings.MINIO_ENDPOINT}
    except Exception as e:
        status["minio"] = {"status": "down", "error": str(e)}

    # Dify
    try:
        import httpx
        with httpx.Client(timeout=5) as client:
            resp = client.get(f"{settings.DIFY_BASE_URL.rstrip('/')}/")
            if resp.status_code < 500:
                status["dify"] = {"status": "up", "url": settings.DIFY_BASE_URL}
            else:
                status["dify"] = {"status": "down", "error": f"HTTP {resp.status_code}"}
    except Exception as e:
        status["dify"] = {"status": "down", "error": str(e)}

    # 综合状态
    all_up = all(
        v.get("status") == "up"
        for k, v in status.items()
        if isinstance(v, dict) and "status" in v
    )
    status["overall"] = "healthy" if all_up else "degraded"

    return status


@app.get("/", tags=["系统"])
def root():
    """API 根路径"""
    return {
        "app": settings.APP_NAME,
        "version": "3.0.0",
        "docs": "/docs" if settings.DEBUG else None,
    }
