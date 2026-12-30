"""
智选商城 · 配置管理
从 .env 文件读取所有环境变量，提供类型安全的配置对象。
"""

import os
from pathlib import Path
from functools import lru_cache

# 项目根目录 = backend/ 的父目录
BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent

# 尝试读取 .env 文件（简单实现，生产环境建议用 python-dotenv）
ENV_FILE = BASE_DIR / ".env"
if ENV_FILE.exists():
    with open(ENV_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


class Settings:
    """全局配置，所有值从环境变量读取。"""

    # ===== 应用 =====
    APP_NAME: str = os.getenv("APP_NAME", "智选商城 API")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-in-production")

    # ===== MySQL（线上远程）=====
    DB_HOST: str = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_NAME: str = os.getenv("DB_NAME", "zx_mall")

    @property
    def DATABASE_URL(self) -> str:
        """SQLAlchemy 数据库连接 URL（pymysql 驱动）"""
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            "?charset=utf8mb4"
        )

    # ===== Redis（Docker 容器，docker-compose 自动启动）=====
    REDIS_HOST: str = os.getenv("REDIS_HOST", "127.0.0.1")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "")
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    # Redis 可用开关（连接失败时自动降级）
    REDIS_ENABLED: bool = True

    # ===== MinIO（Docker 容器，docker-compose 自动启动）=====
    MINIO_ENDPOINT: str = os.getenv("MINIO_ENDPOINT", "127.0.0.1:9000")
    MINIO_ACCESS_KEY: str = os.getenv("MINIO_ACCESS_KEY", "minioadmin")
    MINIO_SECRET_KEY: str = os.getenv("MINIO_SECRET_KEY", "minioadmin")
    MINIO_BUCKET: str = os.getenv("MINIO_BUCKET", "zx-mall")
    MINIO_SECURE: bool = os.getenv("MINIO_SECURE", "false").lower() == "true"
    # MinIO 可用开关（连接失败时自动降级）
    MINIO_ENABLED: bool = True

    # ===== Dify（VM 宝塔代理）=====
    DIFY_BASE_URL: str = os.getenv("DIFY_BASE_URL", "http://127.0.0.1:8080/v1")
    DIFY_API_KEY: str = os.getenv("DIFY_API_KEY", "")
    DIFY_TIMEOUT: int = int(os.getenv("DIFY_TIMEOUT", "60"))
    DIFY_MAX_RETRIES: int = int(os.getenv("DIFY_MAX_RETRIES", "3"))
    DIFY_ENABLED: bool = True
    # 6 个应用 ID（非必需，只有用到对应功能时才校验）
    DIFY_GUIDE_APP_ID: str = os.getenv("DIFY_GUIDE_APP_ID", "")
    DIFY_SERVICE_APP_ID: str = os.getenv("DIFY_SERVICE_APP_ID", "")
    DIFY_COPYWRITING_APP_ID: str = os.getenv("DIFY_COPYWRITING_APP_ID", "")
    DIFY_REVIEW_APP_ID: str = os.getenv("DIFY_REVIEW_APP_ID", "")
    DIFY_COMPETITOR_APP_ID: str = os.getenv("DIFY_COMPETITOR_APP_ID", "")
    DIFY_INSIGHT_APP_ID: str = os.getenv("DIFY_INSIGHT_APP_ID", "")

    # ===== JWT =====
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "120"))
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

    # ===== 业务规则 =====
    CART_EXPIRE_DAYS: int = int(os.getenv("CART_EXPIRE_DAYS", "30"))
    PAYMENT_TIMEOUT_SECONDS: int = int(os.getenv("PAYMENT_TIMEOUT_SECONDS", "900"))
    STOCK_WARNING_THRESHOLD: int = int(os.getenv("STOCK_WARNING_THRESHOLD", "10"))

    @property
    def ORDER_EXPIRE_MINUTES(self) -> int:
        """订单支付过期时间（分钟）= PAYMENT_TIMEOUT_SECONDS / 60"""
        return self.PAYMENT_TIMEOUT_SECONDS // 60


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例（缓存，避免重复解析 .env）"""
    return Settings()
