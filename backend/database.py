"""
智选商城 · 数据库连接管理
SQLAlchemy 引擎 + 会话工厂 + 基类。
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from config import get_settings

settings = get_settings()

# SQLAlchemy 引擎
engine = create_engine(
    settings.DATABASE_URL,
    pool_size=20,
    max_overflow=40,
    pool_recycle=3600,
    pool_pre_ping=True,        # 连接前 ping 检测有效性
    echo=settings.DEBUG,        # DEBUG 模式下打印 SQL
)

# 会话工厂
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# ORM 基类
Base = declarative_base()


# ===== 数据库会话依赖（供 FastAPI Depends 用）=====

def get_db():
    """每个请求获取一个数据库会话，请求结束后自动关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ===== 健康检查 =====

def check_mysql_health() -> dict:
    """检查 MySQL 连接是否正常。"""
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "up", "host": settings.DB_HOST}
    except Exception as e:
        return {"status": "down", "error": str(e)}
