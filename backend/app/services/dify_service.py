"""
智选商城 · Dify 代理服务
封装所有 Dify API 调用：
- Chatflow: SSE 流式代理（导购 / 客服 / 运营助手）
- Workflow: 阻塞调用 + 3 次重试（文案 / 评价 / 竞品 / 洞察）
"""

import asyncio
import json
import logging
import time
from typing import AsyncIterator, Dict, Any, Optional

import httpx

from config import get_settings
from app.middleware.error_handler import AppException

logger = logging.getLogger(__name__)
settings = get_settings()


class DifyException(AppException):
    """Dify 调用异常（继承 AppException，统一错误格式）"""
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(code=status_code, message=message)


class DifyService:
    """Dify 代理服务 —— 单例模式"""

    _instance: Optional["DifyService"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.base_url = settings.DIFY_BASE_URL.rstrip("/")
        self._client: Optional[httpx.AsyncClient] = None
        self._initialized = True

    async def _get_client(self) -> httpx.AsyncClient:
        """获取或创建异步 HTTP 客户端（复用连接池）。"""
        if self._client is None:
            self._client = httpx.AsyncClient(
                timeout=httpx.Timeout(settings.DIFY_TIMEOUT),
                headers={
                    "Authorization": f"Bearer {settings.DIFY_API_KEY}",
                    "Content-Type": "application/json",
                },
            )
        return self._client

    # =========================================================================
    #  Chatflow — SSE 流式代理
    # =========================================================================

    async def chat_stream(
        self,
        app_name: str,
        query: str,
        user_id: int,
        conversation_id: Optional[str] = None,
        inputs: Optional[Dict[str, Any]] = None,
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        流式调用 Dify Chatflow，逐行 yield SSE 事件 dict。

        参数:
            app_name:  内部标识 (guide / customer / operation)
            query:     用户消息文本
            user_id:   当前用户 ID
            conversation_id: Dify 侧会话 ID（续接对话）
            inputs:    额外 inputs（可选）
        """
        client = await self._get_client()
        url = f"{self.base_url}/chat-messages"

        payload: Dict[str, Any] = {
            "query": query,
            "user": str(user_id),
            "inputs": inputs or {},
            "response_mode": "streaming",
        }
        if conversation_id:
            payload["conversation_id"] = conversation_id

        try:
            async with client.stream("POST", url, json=payload) as response:
                if response.status_code >= 400:
                    body = await response.aread()
                    logger.error(
                        f"Dify chat error {response.status_code} for '{app_name}': {body}"
                    )
                    yield {
                        "event": "error",
                        "code": 502,
                        "message": f"Dify 服务异常 (HTTP {response.status_code})",
                    }
                    return

                async for line in response.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    data_str = line[5:].strip()
                    if not data_str:
                        continue
                    try:
                        data = json.loads(data_str)
                        yield data
                    except json.JSONDecodeError:
                        logger.debug(f"Non-JSON SSE line: {data_str[:100]}")

        except httpx.TimeoutException:
            logger.error(f"Dify chat timeout for '{app_name}'")
            yield {
                "event": "error",
                "code": 502,
                "message": "Dify 服务响应超时，请稍后重试",
            }
        except Exception as e:
            logger.error(f"Dify chat exception for '{app_name}': {e}")
            yield {
                "event": "error",
                "code": 502,
                "message": f"AI 服务异常: {str(e)}",
            }

    # =========================================================================
    #  Workflow — 阻塞调用 + 重试
    # =========================================================================

    async def run_workflow(
        self,
        app_name: str,
        inputs: Dict[str, Any],
        user_id: int,
    ) -> Dict[str, Any]:
        """
        阻塞调用 Dify Workflow，支持最多 3 次重试。

        参数:
            app_name: 内部标识 (copywriting / review / competitor / insight)
            inputs:   workflow 输入参数
            user_id:  当前用户 ID

        返回:
            Dify workflow 的 data.outputs 字典

        异常:
            DifyException: 所有重试耗尽后仍失败
        """
        client = await self._get_client()
        url = f"{self.base_url}/workflows/run"

        payload: Dict[str, Any] = {
            "inputs": inputs,
            "user": str(user_id),
            "response_mode": "blocking",
        }

        last_error: Optional[str] = None
        start_time = time.time()

        for attempt in range(1, settings.DIFY_MAX_RETRIES + 1):
            try:
                response = await client.post(url, json=payload)

                if response.status_code == 200:
                    latency = int((time.time() - start_time) * 1000)
                    logger.info(
                        f"Dify workflow '{app_name}' OK (attempt {attempt}, {latency}ms)"
                    )
                    result = response.json()
                    # Dify workflow 返回格式: {"data": {"outputs": {...}, ...}}
                    return result.get("data", result)

                body = response.text[:300]
                last_error = f"Dify 返回 HTTP {response.status_code}"
                logger.warning(
                    f"Dify workflow '{app_name}' attempt {attempt}/{settings.DIFY_MAX_RETRIES}: "
                    f"{response.status_code} {body}"
                )

            except httpx.TimeoutException:
                last_error = "Dify 响应超时"
                logger.warning(
                    f"Dify workflow '{app_name}' attempt {attempt} timeout"
                )
            except Exception as e:
                last_error = str(e)
                logger.warning(
                    f"Dify workflow '{app_name}' attempt {attempt} error: {e}"
                )

            # 指数退避: 1s, 2s, 3s
            if attempt < settings.DIFY_MAX_RETRIES:
                await asyncio.sleep(attempt)

        raise DifyException(
            message=last_error or "Dify 调用失败，请稍后重试",
            status_code=502,
        )


# ===== 单例 =====
dify_service = DifyService()
