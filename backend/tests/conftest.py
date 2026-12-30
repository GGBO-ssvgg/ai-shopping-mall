"""
智选商城 · pytest 配置文件
提供测试数据库、TestClient、认证辅助等通用 fixtures。

两种模式:
- client_offline: 无需数据库，仅测试 401/422/403 等鉴权与校验场景
- client: 需要真实 MySQL 连接，全覆盖集成测试
"""

import os
import sys
import pytest
from typing import Generator
from unittest.mock import MagicMock

# 确保 backend 目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session

from database import Base, get_db
from config import get_settings

settings = get_settings()

# ===== 检测数据库可用性 =====

def _db_available() -> bool:
    """检查数据库是否可连接且库已创建。"""
    try:
        engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, connect_args={"connect_timeout": 3})
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception:
        return False


DB_AVAILABLE = _db_available()

test_engine = None
TestSessionLocal = None

if DB_AVAILABLE:
    test_engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, echo=False)
    TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


# ===== 离线 Fixture（无需数据库）=====

@pytest.fixture
def client_offline() -> Generator[TestClient, None, None]:
    """
    离线 TestClient：使用 Mock DB，数据库操作会失败但鉴权/校验测试正常。
    适用于测试 401（未登录）、422（参数校验）、403（权限不足）等场景。
    """
    from main import app

    mock_db = MagicMock(spec=Session)

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


# ===== 在线 Fixture（需要数据库）=====

@pytest.fixture(scope="session")
def db_available() -> bool:
    """标记数据库是否可用。"""
    return DB_AVAILABLE


@pytest.fixture
def db() -> Generator[Session, None, None]:
    """每个测试函数独立的数据会话（自动回滚）。"""
    if not DB_AVAILABLE:
        pytest.skip("数据库不可用")

    session = TestSessionLocal()
    session.begin()
    try:
        yield session
    finally:
        session.rollback()
        session.close()


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    """在线 TestClient：使用真实数据库事务，测试结束后回滚。"""
    from main import app

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


# ===== 认证辅助 =====

@pytest.fixture
def auth_headers(client: TestClient) -> dict:
    """
    创建测试用户并返回带 Bearer Token 的请求头。
    需要数据库可用。
    """
    import uuid
    unique = uuid.uuid4().hex[:8]
    username = f"testuser_{unique}"
    password = "Test123456"

    resp = client.post("/api/v1/auth/register", json={
        "username": username,
        "password": password,
        "nickname": f"测试用户{unique}",
    })
    assert resp.status_code in (200, 201), f"注册失败: {resp.json()}"

    resp = client.post("/api/v1/auth/login", json={
        "username": username,
        "password": password,
    })
    assert resp.status_code == 200, f"登录失败: {resp.json()}"

    token = resp.json()["data"]["accessToken"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client: TestClient) -> dict:
    """
    创建测试管理员并返回带 Bearer Token 的请求头。
    需要数据库可用且存在 admin 角色用户。
    """
    resp = client.post("/api/v1/auth/login", json={
        "username": "admin",
        "password": "admin123456",
    })
    if resp.status_code != 200:
        client.post("/api/v1/auth/register", json={
            "username": "admin",
            "password": "admin123456",
            "nickname": "管理员",
        })

    resp = client.post("/api/v1/auth/login", json={
        "username": "admin",
        "password": "admin123456",
    })
    assert resp.status_code == 200, f"管理员登录失败: {resp.json()}"
    token = resp.json()["data"]["accessToken"]
    return {"Authorization": f"Bearer {token}"}
