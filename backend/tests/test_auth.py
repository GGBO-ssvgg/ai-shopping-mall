"""
智选商城 · 认证模块测试
- 离线测试（无需 DB）：401/422 参数校验场景
- 在线测试（需要 DB）：注册/登录/个人信息
"""

import uuid
import pytest
from fastapi.testclient import TestClient


class TestRegister:
    """注册接口测试（需要数据库）"""

    def test_register_success(self, client: TestClient):
        """正常注册应返回 200。"""
        unique = uuid.uuid4().hex[:8]
        resp = client.post("/api/v1/auth/register", json={
            "username": f"newuser_{unique}",
            "password": "Pass123456",
            "nickname": f"新用户{unique}",
        })
        assert resp.status_code in (200, 201)
        data = resp.json()
        assert data["code"] in (200, 201)

    def test_register_duplicate_username(self, client: TestClient):
        """重复用户名应返回 409。"""
        unique = uuid.uuid4().hex[:8]
        username = f"dup_{unique}"
        client.post("/api/v1/auth/register", json={
            "username": username, "password": "Pass123456",
        })
        resp = client.post("/api/v1/auth/register", json={
            "username": username, "password": "Pass123456",
        })
        assert resp.status_code == 409


class TestRegisterOffline:
    """注册校验测试（无需数据库）"""

    def test_register_weak_password(self, client_offline: TestClient):
        """弱密码（太短）应返回 422。"""
        unique = uuid.uuid4().hex[:8]
        resp = client_offline.post("/api/v1/auth/register", json={
            "username": f"weak_{unique}",
            "password": "123",
        })
        assert resp.status_code in (400, 422)

    def test_register_missing_fields(self, client_offline: TestClient):
        """缺少必填字段应返回 422。"""
        resp = client_offline.post("/api/v1/auth/register", json={"username": "nobody"})
        assert resp.status_code == 422


class TestLogin:
    """登录测试（需要数据库）"""

    def test_login_success(self, client: TestClient, auth_headers: dict):
        """使用已注册用户登录应返回 Token。"""
        assert auth_headers["Authorization"].startswith("Bearer ")

    def test_login_wrong_password(self, client: TestClient):
        """错误密码应返回 401。"""
        unique = uuid.uuid4().hex[:8]
        client.post("/api/v1/auth/register", json={
            "username": f"lpw_{unique}", "password": "RightPass123",
        })
        resp = client.post("/api/v1/auth/login", json={
            "username": f"lpw_{unique}", "password": "WrongPass456",
        })
        assert resp.status_code == 401


class TestLoginOffline:
    """登录校验测试（无需数据库）"""

    def test_login_missing_fields(self, client_offline: TestClient):
        """缺少必填字段应返回 422。"""
        resp = client_offline.post("/api/v1/auth/login", json={"username": "test"})
        assert resp.status_code == 422


class TestProfile:
    """个人信息测试（需要数据库）"""

    def test_get_profile(self, client: TestClient, auth_headers: dict):
        """已登录用户获取个人信息应返回 200。"""
        resp = client.get("/api/v1/auth/profile", headers=auth_headers)
        assert resp.status_code == 200

    def test_update_profile(self, client: TestClient, auth_headers: dict):
        """更新个人信息应返回 200。"""
        resp = client.put("/api/v1/auth/profile", headers=auth_headers, json={"nickname": "新昵称"})
        assert resp.status_code == 200

    def test_change_password(self, client: TestClient, auth_headers: dict):
        """修改密码接口可达性测试。"""
        resp = client.put("/api/v1/auth/password", headers=auth_headers, json={
            "oldPassword": "Test123456", "newPassword": "NewPass789",
        })
        assert resp.status_code in (200, 400, 422)


class TestProfileOffline:
    """个人信息鉴权测试（无需数据库）"""

    def test_get_profile_no_token(self, client_offline: TestClient):
        """未登录访问个人信息应返回 401。"""
        resp = client_offline.get("/api/v1/auth/me")
        assert resp.status_code == 401


class TestHealthCheck:
    """健康检查测试（无需数据库）"""

    def test_health_check(self, client_offline: TestClient):
        """健康检查应返回 200。"""
        resp = client_offline.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert "overall" in data

    def test_root_endpoint(self, client_offline: TestClient):
        """根路径应返回应用信息。"""
        resp = client_offline.get("/")
        assert resp.status_code == 200
        data = resp.json()
        assert data["app"] == "智选商城 API"
