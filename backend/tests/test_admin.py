"""
智选商城 · 管理端 & 上传 & AI 模块测试
- 离线测试：401/403 鉴权
- 在线测试：管理功能
"""

import pytest
from fastapi.testclient import TestClient


class TestAdminOffline:
    """管理端鉴权测试（无需数据库）"""

    def test_dashboard_no_auth(self, client_offline: TestClient):
        """未登录访问 Dashboard 应返回 401。"""
        resp = client_offline.get("/api/v1/admin/dashboard")
        assert resp.status_code == 401

    def test_admin_products_no_auth(self, client_offline: TestClient):
        """未登录访问管理端商品应返回 401。"""
        resp = client_offline.get("/api/v1/admin/products")
        assert resp.status_code == 401

    def test_admin_orders_no_auth(self, client_offline: TestClient):
        """未登录访问管理端订单应返回 401。"""
        resp = client_offline.get("/api/v1/admin/orders")
        assert resp.status_code == 401

    def test_admin_customers_no_auth(self, client_offline: TestClient):
        """未登录访问客户管理应返回 401。"""
        resp = client_offline.get("/api/v1/admin/customers")
        assert resp.status_code == 401


class TestUploadOffline:
    """文件上传鉴权测试（无需数据库）"""

    def test_upload_no_auth(self, client_offline: TestClient):
        """未登录上传应返回 401。"""
        resp = client_offline.post("/api/v1/upload")
        assert resp.status_code == 401

    def test_get_url_no_auth(self, client_offline: TestClient):
        """未登录获取文件 URL 应返回 401。"""
        resp = client_offline.post("/api/v1/upload/url", json={
            "objectName": "test/file.txt",
        })
        assert resp.status_code == 401

    def test_delete_file_no_auth(self, client_offline: TestClient):
        """未登录删除文件应返回 401。"""
        resp = client_offline.post("/api/v1/upload/delete", json={
            "objectName": "test/file.txt",
        })
        assert resp.status_code == 401


class TestAIOffline:
    """AI 模块鉴权测试（无需数据库）"""

    def test_chat_no_auth(self, client_offline: TestClient):
        """未登录 AI 对话应返回 401。"""
        resp = client_offline.post("/api/v1/ai/chat", json={"message": "你好"})
        assert resp.status_code in (401, 422)

    def test_admin_ai_no_auth(self, client_offline: TestClient):
        """未登录管理端 AI 应返回 401。"""
        resp = client_offline.post("/api/v1/admin/ai/copywriting", json={
            "productName": "测试商品", "style": "marketing",
        })
        assert resp.status_code == 401
