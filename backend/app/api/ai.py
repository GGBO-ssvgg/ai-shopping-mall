"""
智选商城 · AI 代理路由
所有 AI 调用统一走 FastAPI → Dify VM（HTTP 调用，不部署 Dify）
"""
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.deps import get_current_user, get_db, get_merchant_user
from app.models.user import User
from app.models.ai import (
    AiChatSession,
    AiChatMessage,
    AiCallLog,
    ReviewSummary,
    CopywritingRecord,
    InsightReport,
    DifyApp,
)
from app.models.product import Product
from app.schemas.ai import (
    ChatRequest,
    ChatSessionOut,
    ChatMessageOut,
    CopywritingRequest,
    CopywritingOut,
    ReviewSummaryOut,
    CompetitorRequest,
    CompetitorOut,
    InsightRequest,
    InsightOut,
)
from app.schemas.common import ApiResponse, ListData
from app.services.dify_service import dify_service, DifyException

logger = logging.getLogger(__name__)

# 两个 router：用户端 /ai  和  管理端 /admin/ai
user_router = APIRouter(prefix="/ai", tags=["AI 用户端"])
admin_router = APIRouter(prefix="/admin/ai", tags=["AI 管理端"])


# ==============================
#  内部工具函数
# ==============================

# 用户端 / 管理端共享的 agent-key → Dify-app-key 映射
AGENT_MAP = {
    "guide": "guide",           # 购物导购
    "customer": "customer",     # 智能客服
    "operation": "insight",     # 运营助手（管理端对话用）
}

STYLE_MAP = {
    "planting": "种草型",
    "professional": "专业型",
    "promo": "促销型",
    "minimal": "简洁型",
}


def _get_or_create_app(db: Session, key: str, app_type: str) -> DifyApp:
    app = db.query(DifyApp).filter(DifyApp.app_key == key).first()
    if not app:
        app = DifyApp(app_key=key, app_name=key, app_type=app_type, is_active=True)
        db.add(app)
        db.flush()
    return app


def _log_call(db: Session, dify_app_id: int, user_id: int, session_id: Optional[int],
              input_params: dict, output_summary: str, tokens: int = 0,
              latency_ms: int = 0, status: str = "success", error: Optional[str] = None):
    """写入 ai_call_logs（容错，不抛异常）"""
    try:
        log = AiCallLog(
            dify_app_id=dify_app_id,
            user_id=user_id,
            session_id=session_id,
            input_params=input_params,
            output_summary=output_summary[:500],
            tokens_used=tokens,
            latency_ms=latency_ms,
            status=status,
            error_message=error,
            created_at=datetime.now(timezone.utc),
        )
        db.add(log)
        db.commit()
    except Exception as e:
        logger.warning(f"写入调用日志失败: {e}")
        db.rollback()


# ==============================
#  用户端 — SSE 对话
# ==============================

@user_router.post("/chat")
async def ai_chat(
    body: ChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    SSE 流式对话端点。
    前端用 EventSource 连接，实时接收 AI 回复。
    
    首次对话不传 sessionId，服务端返回 X-Session-Id 响应头；
    续接对话传 sessionId。
    """
    agent = body.message[:20]  # 简化：统一走 guide 智能体
    # 也可以通过 query param 指定 agent，这里先统一
    agent_key = "guide"
    dify_app = _get_or_create_app(db, agent_key, "chatflow")

    # 获取或创建会话
    session = None
    conversation_id = None

    if body.session_id:
        session = (
            db.query(AiChatSession)
            .filter(AiChatSession.id == body.session_id,
                    AiChatSession.user_id == user.id,
                    AiChatSession.is_active == True)
            .first()
        )
        if session:
            conversation_id = session.dify_conversation_id

    if not session:
        session = AiChatSession(
            user_id=user.id,
            dify_app_id=dify_app.id,
            message_count=0,
            is_active=True,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        db.add(session)
        db.flush()

    session_id = session.id
    collected_events: list = []
    sent_session_id = False

    async def event_generator():
        nonlocal sent_session_id
        start = datetime.now(timezone.utc)
        try:
            async for evt in dify_service.chat_stream(
                app_name=agent_key,
                query=body.message,
                user_id=user.id,
                conversation_id=conversation_id,
            ):
                collected_events.append(evt)

                # 首条消息附带 sessionId
                if not sent_session_id and evt.get("event") in ("message", "agent_message"):
                    evt["sessionId"] = session_id
                    sent_session_id = True

                yield f"data: {json.dumps(evt, ensure_ascii=False)}\n\n"

        except Exception as e:
            logger.error(f"SSE 流异常: {e}")
            yield f"data: {json.dumps({'event': 'error', 'message': str(e)}, ensure_ascii=False)}\n\n"

        finally:
            # 异步存储对话记录
            await _persist_chat(db, session, user, body.message, collected_events)

    response = StreamingResponse(event_generator(), media_type="text/event-stream")
    response.headers["X-Session-Id"] = str(session_id)
    response.headers["Cache-Control"] = "no-cache"
    response.headers["X-Accel-Buffering"] = "no"
    return response


async def _persist_chat(db: Session, session: AiChatSession, user: User,
                         user_message: str, events: list):
    """存储对话记录到 DB"""
    try:
        full_parts = []
        conv_id = session.dify_conversation_id
        tokens = 0

        for evt in events:
            t = evt.get("event", "")
            if t == "message":
                full_parts.append(evt.get("answer", ""))
            elif t == "message_end":
                conv_id = evt.get("conversation_id") or conv_id
                meta = evt.get("metadata", {}) or {}
                tokens = meta.get("usage", {}).get("total_tokens", 0) if isinstance(meta, dict) else 0
            elif t == "agent_message":
                full_parts.append(evt.get("answer", ""))

        full_text = "".join(full_parts)

        if conv_id:
            session.dify_conversation_id = conv_id
        session.message_count = (session.message_count or 0) + 2
        if not session.title:
            session.title = user_message[:30] + ("..." if len(user_message) > 30 else "")
        session.updated_at = datetime.now(timezone.utc)
        db.add(session)

        db.add(AiChatMessage(session_id=session.id, role="user",
                             content=user_message, created_at=datetime.now(timezone.utc)))
        db.add(AiChatMessage(session_id=session.id, role="assistant",
                             content=full_text or "(空回复)",
                             metadata_json={"tokens_used": tokens},
                             created_at=datetime.now(timezone.utc)))
        db.commit()
    except Exception as e:
        logger.error(f"存储对话失败: {e}")
        db.rollback()


# ==============================
#  用户端 — 会话管理
# ==============================

@user_router.get("/sessions", response_model=ApiResponse[ListData[ChatSessionOut]])
def list_sessions(
    page: int = Query(1, ge=1, alias="pageNum"),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取当前用户的对话会话列表"""
    q = db.query(AiChatSession).filter(
        AiChatSession.user_id == user.id,
        AiChatSession.is_active == True,
    ).order_by(AiChatSession.updated_at.desc())

    total = q.count()
    items = q.offset((page - 1) * page_size).limit(page_size).all()

    return ApiResponse(data=ListData(
        items=[ChatSessionOut.model_validate(s) for s in items],
        total=total,
        page=page,
        pageSize=page_size,
    ))


@user_router.get("/sessions/{session_id}/messages",
                 response_model=ApiResponse[ListData[ChatMessageOut]])
def list_messages(
    session_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取某个会话的消息历史"""
    session = db.query(AiChatSession).filter(
        AiChatSession.id == session_id,
        AiChatSession.user_id == user.id,
    ).first()
    if not session:
        return ApiResponse(code=404, message="会话不存在")

    msgs = db.query(AiChatMessage).filter(
        AiChatMessage.session_id == session_id,
    ).order_by(AiChatMessage.created_at.asc()).all()

    return ApiResponse(data=ListData(
        items=[ChatMessageOut.model_validate(m) for m in msgs],
        total=len(msgs),
    ))


@user_router.delete("/sessions/{session_id}")
def delete_session(
    session_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """软删除会话"""
    session = db.query(AiChatSession).filter(
        AiChatSession.id == session_id,
        AiChatSession.user_id == user.id,
    ).first()
    if not session:
        return ApiResponse(code=404, message="会话不存在")
    session.is_active = False
    db.commit()
    return ApiResponse(message="已删除")


# ==============================
#  用户端 — 评价总结
# ==============================

@user_router.get("/products/{product_id}/review-summary",
                 response_model=ApiResponse[ReviewSummaryOut])
async def get_review_summary(
    product_id: int,
    db: Session = Depends(get_db),
):
    """
    获取 AI 评价总结（24h 缓存）。
    公开接口，无需登录。
    """
    # 查缓存
    cached = db.query(ReviewSummary).filter(
        ReviewSummary.product_id == product_id,
    ).first()

    if cached:
        age = datetime.now(timezone.utc) - cached.generated_at
        if age < timedelta(hours=24):
            return ApiResponse(data=ReviewSummaryOut(
                content=cached.content,
                keywords=cached.keywords_json,
                cached=True,
            ))

    # 缓存过期或不存在 → 调用 Dify
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return ApiResponse(code=404, message="商品不存在")

    try:
        result = await dify_service.run_workflow(
            app_name="review",
            inputs={"product_id": str(product_id), "product_name": product.name},
            user_id=0,
        )
    except Exception as e:
        logger.warning(f"评价总结生成失败: {e}")
        return ApiResponse(data=ReviewSummaryOut(
            content="暂无 AI 评价总结",
            keywords={},
            cached=False,
        ))

    content = result.get("outputs", {}).get("summary", "") or str(result)
    keywords = result.get("outputs", {}).get("keywords", {}) or {}

    # 写入缓存
    if cached:
        cached.content = content
        cached.keywords_json = keywords
        cached.generated_at = datetime.now(timezone.utc)
    else:
        db.add(ReviewSummary(
            product_id=product_id,
            content=content,
            keywords_json=keywords,
            generated_at=datetime.now(timezone.utc),
        ))
    db.commit()

    return ApiResponse(data=ReviewSummaryOut(content=content, keywords=keywords, cached=False))


# ==============================
#  管理端 — 运营助手对话（复用 SSE）
# ==============================

@admin_router.post("/chat")
async def admin_ai_chat(
    body: ChatRequest,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    """管理端 AI 运营助手（SSE 流式）"""
    agent_key = "operation"
    dify_app = _get_or_create_app(db, agent_key, "chatflow")

    session = None
    conversation_id = None
    if body.session_id:
        session = db.query(AiChatSession).filter(
            AiChatSession.id == body.session_id,
            AiChatSession.user_id == user.id,
            AiChatSession.is_active == True,
        ).first()
        if session:
            conversation_id = session.dify_conversation_id

    if not session:
        session = AiChatSession(
            user_id=user.id,
            dify_app_id=dify_app.id,
            message_count=0,
            is_active=True,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        db.add(session)
        db.flush()

    session_id = session.id
    collected_events = []
    sent_session_id = False

    async def gen():
        nonlocal sent_session_id
        try:
            async for evt in dify_service.chat_stream(
                app_name=agent_key,
                query=body.message,
                user_id=user.id,
                conversation_id=conversation_id,
            ):
                collected_events.append(evt)
                if not sent_session_id and evt.get("event") in ("message", "agent_message"):
                    evt["sessionId"] = session_id
                    sent_session_id = True
                yield f"data: {json.dumps(evt, ensure_ascii=False)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'event': 'error', 'message': str(e)}, ensure_ascii=False)}\n\n"
        finally:
            await _persist_chat(db, session, user, body.message, collected_events)

    resp = StreamingResponse(gen(), media_type="text/event-stream")
    resp.headers["X-Session-Id"] = str(session_id)
    resp.headers["Cache-Control"] = "no-cache"
    resp.headers["X-Accel-Buffering"] = "no"
    return resp


# ==============================
#  管理端 — 文案生成
# ==============================

@admin_router.post("/copywriting", response_model=ApiResponse[CopywritingOut])
async def generate_copywriting(
    body: CopywritingRequest,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    """AI 生成商品营销文案（4 种风格）"""
    product = db.query(Product).filter(Product.id == body.product_id).first()
    if not product:
        return ApiResponse(code=404, message="商品不存在")

    dify_app = _get_or_create_app(db, "copywriting", "workflow")

    import time as _time
    start = _time.time()

    try:
        result = await dify_service.run_workflow(
            app_name="copywriting",
            inputs={
                "product_name": product.name,
                "category": product.category_id or "",
                "style": body.style,
            },
            user_id=user.id,
        )
        latency = int((_time.time() - start) * 1000)
    except DifyException as e:
        _log_call(db, dify_app.id, user.id, None,
                  {"product_id": body.product_id, "style": body.style},
                  "", 0, 0, "error", str(e.message))
        return ApiResponse(code=502, message=f"AI 生成失败: {e.message}")

    outputs = result.get("outputs", {}) or {}

    # 存储记录
    record = CopywritingRecord(
        product_id=body.product_id,
        user_id=user.id,
        style=body.style,
        title_output=outputs.get("title", ""),
        short_desc=outputs.get("short_desc", ""),
        detail_text=outputs.get("detail_text", ""),
        created_at=datetime.now(timezone.utc),
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    _log_call(db, dify_app.id, user.id, None,
              {"product_id": body.product_id, "style": body.style},
              outputs.get("title", "")[:200],
              0, latency, "success")

    return ApiResponse(data=CopywritingOut(
        recordId=record.id,
        title=record.title_output,
        shortDesc=record.short_desc,
        detailText=record.detail_text,
    ))


# ==============================
#  管理端 — 竞品分析
# ==============================

@admin_router.post("/competitor", response_model=ApiResponse[CompetitorOut])
async def competitor_analysis(
    body: CompetitorRequest,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    """AI 竞品分析"""
    product = db.query(Product).filter(Product.id == body.product_id).first()
    if not product:
        return ApiResponse(code=404, message="商品不存在")

    dify_app = _get_or_create_app(db, "competitor", "workflow")

    try:
        result = await dify_service.run_workflow(
            app_name="competitor",
            inputs={"product_name": product.name, "category": product.category_id or ""},
            user_id=user.id,
        )
    except DifyException as e:
        return ApiResponse(code=502, message=f"竞品分析失败: {e.message}")

    outputs = result.get("outputs", {}) or {}
    return ApiResponse(data=CompetitorOut(
        product={"id": product.id, "name": product.name},
        competitors=outputs.get("competitors"),
        analysis=outputs.get("analysis", ""),
        priceSuggestion=outputs.get("price_suggestion"),
    ))


# ==============================
#  管理端 — 运营洞察
# ==============================

@admin_router.post("/insights", response_model=ApiResponse[InsightOut])
async def generate_insights(
    body: InsightRequest,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    """AI 运营洞察报告"""
    dify_app = _get_or_create_app(db, "insight", "workflow")

    try:
        result = await dify_service.run_workflow(
            app_name="insight",
            inputs={
                "date_start": body.date_range_start.isoformat(),
                "date_end": body.date_range_end.isoformat(),
            },
            user_id=user.id,
        )
    except DifyException as e:
        return ApiResponse(code=502, message=f"洞察生成失败: {e.message}")

    outputs = result.get("outputs", {}) or {}
    content = outputs.get("report", "") or str(result)

    report = InsightReport(
        dify_app_id=dify_app.id,
        user_id=user.id,
        date_range_start=body.date_range_start,
        date_range_end=body.date_range_end,
        content=content,
        metrics_json=outputs.get("metrics"),
        created_at=datetime.now(timezone.utc),
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return ApiResponse(data=InsightOut(
        reportId=report.id,
        content=content,
        metrics=outputs.get("metrics"),
    ))


# ==============================
#  管理端 — 会话复用（用户端通用接口）
# ==============================

@admin_router.get("/sessions", response_model=ApiResponse[ListData[ChatSessionOut]])
def admin_list_sessions(
    page: int = Query(1, ge=1, alias="pageNum"),
    page_size: int = Query(20, ge=1, le=100, alias="pageSize"),
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    """管理端会话列表"""
    q = db.query(AiChatSession).filter(
        AiChatSession.user_id == user.id,
        AiChatSession.is_active == True,
    ).order_by(AiChatSession.updated_at.desc())

    total = q.count()
    items = q.offset((page - 1) * page_size).limit(page_size).all()
    return ApiResponse(data=ListData(
        items=[ChatSessionOut.model_validate(s) for s in items],
        total=total,
        page=page,
        pageSize=page_size,
    ))


@admin_router.get("/sessions/{session_id}/messages",
                  response_model=ApiResponse[ListData[ChatMessageOut]])
def admin_list_messages(
    session_id: int,
    user: User = Depends(get_merchant_user),
    db: Session = Depends(get_db),
):
    """管理端消息历史"""
    session = db.query(AiChatSession).filter(
        AiChatSession.id == session_id, AiChatSession.user_id == user.id
    ).first()
    if not session:
        return ApiResponse(code=404, message="会话不存在")
    msgs = db.query(AiChatMessage).filter(
        AiChatMessage.session_id == session_id
    ).order_by(AiChatMessage.created_at.asc()).all()
    return ApiResponse(data=ListData(
        items=[ChatMessageOut.model_validate(m) for m in msgs],
        total=len(msgs),
    ))
