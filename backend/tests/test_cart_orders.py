"""
智选商城 · 购物车 & 订单 & 退款模块测试
- 离线测试：401/422 鉴权与校验
- 在线测试：完整业务流程
"""

import pytest
from fastapi.testclient import TestClient


class TestCart:
    """购物车测试（需要数据库）"""

    def test_get_cart_empty(self, client: TestClient, auth_headers: dict):
        """空购物车应返回 200。"""
        resp = client.get("/api/v1/cart", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 200
        assert isinstance(data["data"]["items"], list)

    def test_add_to_cart_invalid_sku(self, client: TestClient, auth_headers: dict):
        """添加不存在的 SKU 应返回 400 或 404。"""
        resp = client.post("/api/v1/cart", headers=auth_headers, json={
            "skuId": 99999, "quantity": 1,
        })
        assert resp.status_code in (400, 404)


class TestCartOffline:
    """购物车鉴权测试（无需数据库）"""

    def test_add_to_cart_no_auth(self, client_offline: TestClient):
        """未登录添加购物车应返回 401。"""
        resp = client_offline.post("/api/v1/cart", json={"skuId": 1, "quantity": 1})
        assert resp.status_code == 401

    def test_update_cart_item_no_auth(self, client_offline: TestClient):
        """未登录更新购物车应返回 401。"""
        resp = client_offline.put("/api/v1/cart/1", json={"quantity": 2})
        assert resp.status_code == 401

    def test_delete_cart_item_no_auth(self, client_offline: TestClient):
        """未登录删除购物车应返回 401。"""
        resp = client_offline.delete("/api/v1/cart/1")
        assert resp.status_code == 401

    def test_clear_cart_no_auth(self, client_offline: TestClient):
        """未登录清空购物车应返回 401。"""
        resp = client_offline.delete("/api/v1/cart")
        assert resp.status_code == 401


class TestOrders:
    """订单测试（需要数据库）"""

    def test_list_orders(self, client: TestClient, auth_headers: dict):
        """已登录查看订单应返回 200。"""
        resp = client.get("/api/v1/orders", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["code"] == 200

    def test_get_order_not_found(self, client: TestClient, auth_headers: dict):
        """查看不存在的订单应返回 404。"""
        resp = client.get("/api/v1/orders/99999", headers=auth_headers)
        assert resp.status_code == 404

    def test_cancel_order_not_found(self, client: TestClient, auth_headers: dict):
        """取消不存在的订单应返回 400 或 404。"""
        resp = client.post("/api/v1/orders/99999/cancel", headers=auth_headers)
        assert resp.status_code in (400, 404)


class TestOrdersOffline:
    """订单鉴权测试（无需数据库）"""

    def test_list_orders_no_auth(self, client_offline: TestClient):
        """未登录查看订单应返回 401。"""
        resp = client_offline.get("/api/v1/orders")
        assert resp.status_code == 401

    def test_create_order_empty_body(self, client_offline: TestClient):
        """空请求创建订单——未登录先返回 401。"""
        resp = client_offline.post("/api/v1/orders", json={})
        # 鉴权先于参数校验执行
        assert resp.status_code == 401

    def test_pay_order_no_auth(self, client_offline: TestClient):
        """未登录支付应返回 401。"""
        resp = client_offline.post("/api/v1/orders/1/pay", json={"paymentMethod": "alipay"})
        assert resp.status_code == 401

    def test_confirm_receipt_no_auth(self, client_offline: TestClient):
        """未登录确认收货应返回 401。"""
        resp = client_offline.post("/api/v1/orders/1/confirm")
        assert resp.status_code == 401


class TestRefundsOffline:
    """退款鉴权测试（无需数据库）"""

    def test_list_refunds_no_auth(self, client_offline: TestClient):
        """未登录查看退款应返回 401。"""
        resp = client_offline.get("/api/v1/refunds")
        assert resp.status_code == 401

    def test_create_refund_no_auth(self, client_offline: TestClient):
        """未登录创建退款应返回 401。"""
        resp = client_offline.post("/api/v1/refunds", json={
            "orderId": 1, "orderItemId": 1, "reason": "不想要了",
        })
        assert resp.status_code == 401
