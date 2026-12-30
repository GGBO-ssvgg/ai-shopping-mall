"""
智选商城 · WebSocket 端点
GET /ws?token=xxx — 建立 WebSocket 连接，接收实时消息推送。
"""

import asyncio
import json
import logging
from datetime import datetime

from fastapi import WebSocket, WebSocketDisconnect, Query

from app.services.ws_manager import ws_manager
from app.services.auth_service import decode_access_token

logger = logging.getLogger(__name__)

# 心跳间隔（秒）
HEARTBEAT_INTERVAL = 30


async def websocket_endpoint(
    ws: WebSocket,
    token: str = Query(..., description="JWT access token"),
):
    """
    WebSocket 实时通信端点。

    连接时需要携带 JWT Token 认证：
        ws://host/ws?token=xxx

    服务端推送的消息格式：
        {"type": "order_status", "data": {...}}
        {"type": "payment_timeout", "data": {...}}
        {"type": "stock_alert", "data": {...}}
    """
    # 1. 验证 Token
    try:
        payload = decode_access_token(token)
        user_id = payload.get("user_id")
        if not user_id:
            await ws.close(code=4001, reason="Token 无效")
            return
    except Exception as e:
        await ws.close(code=4001, reason=f"认证失败: {e}")
        return

    # 2. 建立连接
    await ws_manager.connect(user_id, ws)

    try:
        # 3. 心跳循环
        while True:
            try:
                # 等待客户端消息（ping/pong 或自定义消息）
                data = await asyncio.wait_for(
                    ws.receive_text(),
                    timeout=HEARTBEAT_INTERVAL,
                )

                # 客户端可能发送 ping，回复 pong
                try:
                    msg = json.loads(data)
                    if msg.get("type") == "ping":
                        await ws.send_text(json.dumps({
                            "type": "pong",
                            "data": {"timestamp": datetime.now().isoformat()},
                        }, ensure_ascii=False))
                except json.JSONDecodeError:
                    pass  # 忽略非 JSON 消息

            except asyncio.TimeoutError:
                # 超时发送服务端心跳
                try:
                    await ws.send_text(json.dumps({
                        "type": "heartbeat",
                        "data": {"timestamp": datetime.now().isoformat()},
                    }, ensure_ascii=False))
                except Exception:
                    break  # 发送失败则断开

    except WebSocketDisconnect:
        logger.info(f"🔌 WebSocket 客户端主动断开: user_id={user_id}")
    except Exception as e:
        logger.warning(f"🔌 WebSocket 异常断开: user_id={user_id}, error={e}")
    finally:
        await ws_manager.disconnect(user_id, ws)


def register_websocket(app):
    """
    在 FastAPI 应用上注册 WebSocket 端点。

    用法: register_websocket(app)
    """
    app.add_websocket_route("/ws", websocket_endpoint)
