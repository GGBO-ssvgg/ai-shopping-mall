"""
智选商城 · WebSocket 连接管理
管理所有 WebSocket 连接，支持按用户推送实时消息。
"""

import json
import asyncio
import logging
from typing import Optional

from fastapi import WebSocket
from starlette.websockets import WebSocketDisconnect, WebSocketState

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    WebSocket 连接管理器（单例）。

    每个用户可以有多个连接（多标签页），以 user_id 为 key 存储。
    """

    _instance: Optional["ConnectionManager"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._connections: dict[int, set[WebSocket]] = {}
        return cls._instance

    # ===== 连接管理 =====

    async def connect(self, user_id: int, ws: WebSocket):
        """接受 WebSocket 连接并注册。"""
        await ws.accept()

        if user_id not in self._connections:
            self._connections[user_id] = set()

        self._connections[user_id].add(ws)
        logger.info(f"🔌 WebSocket 连接: user_id={user_id} (共 {len(self._connections[user_id])} 个连接)")

        # 发送连接成功消息
        await self._send_json(ws, {
            "type": "connected",
            "data": {"userId": user_id, "message": "连接成功"},
        })

    async def disconnect(self, user_id: int, ws: WebSocket):
        """断开 WebSocket 连接并注销。"""
        if user_id in self._connections:
            self._connections[user_id].discard(ws)
            if not self._connections[user_id]:
                del self._connections[user_id]
            logger.info(f"🔌 WebSocket 断开: user_id={user_id}")

        try:
            if ws.client_state != WebSocketState.DISCONNECTED:
                await ws.close()
        except Exception:
            pass

    # ===== 消息推送 =====

    async def send_to_user(self, user_id: int, msg_type: str, data: dict):
        """向指定用户的所有连接推送消息。"""
        message = {"type": msg_type, "data": data}
        if user_id in self._connections:
            dead = set()
            for ws in self._connections[user_id]:
                try:
                    await self._send_json(ws, message)
                except Exception:
                    dead.add(ws)

            # 清理已断开的连接
            for ws in dead:
                self._connections[user_id].discard(ws)

    async def broadcast(self, msg_type: str, data: dict):
        """向所有已连接用户广播消息。"""
        for user_id in list(self._connections.keys()):
            await self.send_to_user(user_id, msg_type, data)

    async def send_to_merchants(self, msg_type: str, data: dict):
        """
        向所有商家/管理员用户推送（需要事先知道哪些 user_id 是商家）。
        这里简化实现：广播所有用户，前端按需过滤。
        """
        await self.broadcast(msg_type, data)

    # ===== 便捷推送方法 =====

    async def notify_order_status(self, user_id: int, order_no: str, status: str, extra: dict | None = None):
        """通知用户订单状态变更。"""
        data = {
            "orderNo": order_no,
            "status": status,
            **(extra or {}),
        }
        await self.send_to_user(user_id, "order_status", data)

    async def notify_payment_timeout(self, user_id: int, order_no: str):
        """通知用户支付超时。"""
        await self.send_to_user(user_id, "payment_timeout", {
            "orderNo": order_no,
            "message": "订单支付已超时，请重新下单",
        })

    async def notify_stock_alert(self, merchant_ids: list[int], product_name: str):
        """通知商家库存预警。"""
        for user_id in merchant_ids:
            await self.send_to_user(user_id, "stock_alert", {
                "productName": product_name,
                "message": f"商品「{product_name}」库存不足，请及时补货",
            })

    async def notify_new_refund(self, merchant_user_id: int, refund_id: int, order_no: str):
        """通知商家有新的退款申请。"""
        await self.send_to_user(merchant_user_id, "new_refund", {
            "refundId": refund_id,
            "orderNo": order_no,
            "message": f"订单 {order_no} 有新的退款申请",
        })

    # ===== 连接统计 =====

    @property
    def active_users(self) -> int:
        """当前活跃用户数。"""
        return len(self._connections)

    @property
    def active_connections(self) -> int:
        """当前活跃连接数。"""
        return sum(len(conns) for conns in self._connections.values())

    # ===== 内部工具 =====

    @staticmethod
    async def _send_json(ws: WebSocket, data: dict):
        """安全发送 JSON 消息。"""
        if ws.client_state == WebSocketState.CONNECTED:
            await ws.send_text(json.dumps(data, ensure_ascii=False))


# 全局单例
ws_manager = ConnectionManager()


# ===== 同步包装器 =====

def push_to_user_sync(user_id: int, msg_type: str, data: dict):
    """
    同步包装器：从非 async 代码中安全地推送 WebSocket 消息。
    使用 asyncio.ensure_future 在事件循环中调度，不会阻塞调用方。
    """
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.ensure_future(ws_manager.send_to_user(user_id, msg_type, data))
    except RuntimeError:
        pass  # 没有事件循环，忽略


def push_to_users_sync(user_ids: list[int], msg_type: str, data: dict):
    """同步包装器：向多个用户推送。"""
    for uid in user_ids:
        push_to_user_sync(uid, msg_type, data)
