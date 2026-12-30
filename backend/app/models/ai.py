"""
智选商城 · AI 相关 ORM 模型
Dify 应用 / 会话 / 消息 / 调用日志 / 评价总结 / 文案记录 / 洞察报告
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Date, Boolean, JSON
from sqlalchemy.orm import relationship
from app.models.base import BaseModel


class DifyApp(BaseModel):
    """Dify 应用注册表"""
    __tablename__ = "dify_apps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    app_key = Column(String(50), unique=True, nullable=False, comment="内部标识: guide/customer/operation/copywriting/review/competitor/insight")
    app_name = Column(String(100), nullable=False, comment="应用名称")
    app_type = Column(Enum("chatflow", "workflow"), nullable=False, comment="应用类型")
    dify_app_id = Column(String(100), comment="Dify 平台的 App ID")
    is_active = Column(Boolean, default=True)

    # 外键关系
    sessions = relationship("AiChatSession", back_populates="dify_app")
    call_logs = relationship("AiCallLog", back_populates="dify_app")


class AiChatSession(BaseModel):
    """AI 对话会话"""
    __tablename__ = "ai_chat_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    dify_app_id = Column(Integer, ForeignKey("dify_apps.id"), nullable=False)
    dify_conversation_id = Column(String(100), comment="Dify 端 conversation_id")
    title = Column(String(200), comment="自动摘要标题")
    message_count = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)

    dify_app = relationship("DifyApp", back_populates="sessions")
    messages = relationship("AiChatMessage", back_populates="session", order_by="AiChatMessage.created_at")


class AiChatMessage(BaseModel):
    """AI 对话消息"""
    __tablename__ = "ai_chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("ai_chat_sessions.id", ondelete="CASCADE"), nullable=False)
    role = Column(Enum("user", "assistant"), nullable=False)
    content = Column(Text, nullable=False)
    metadata_json = Column("metadata", JSON, comment="Dify 返回的额外信息")

    session = relationship("AiChatSession", back_populates="messages")


class AiCallLog(BaseModel):
    """AI 调用日志"""
    __tablename__ = "ai_call_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    dify_app_id = Column(Integer, ForeignKey("dify_apps.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"))
    session_id = Column(Integer, ForeignKey("ai_chat_sessions.id"))
    input_params = Column(JSON)
    output_summary = Column(String(500))
    tokens_used = Column(Integer)
    latency_ms = Column(Integer)
    status = Column(Enum("success", "error"), nullable=False)
    error_message = Column(Text)

    dify_app = relationship("DifyApp", back_populates="call_logs")


class ReviewSummary(BaseModel):
    """评价总结缓存（24h 过期）"""
    __tablename__ = "review_summaries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, unique=True)
    content = Column(Text, nullable=False, comment="AI 评价总结")
    keywords_json = Column("keywords", JSON, comment="关键词 + 情感")
    generated_at = Column(DateTime, comment="用于 24h 过期判断")


class CopywritingRecord(BaseModel):
    """文案生成记录"""
    __tablename__ = "copywriting_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    style = Column(Enum("planting", "professional", "promo", "minimal"), nullable=False)
    title_output = Column(String(500))
    short_desc = Column(String(500))
    detail_text = Column(Text)
    applied = Column(Boolean, default=False)


class InsightReport(BaseModel):
    """运营洞察报告"""
    __tablename__ = "insight_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    dify_app_id = Column(Integer, ForeignKey("dify_apps.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date_range_start = Column(Date, nullable=False)
    date_range_end = Column(Date, nullable=False)
    content = Column(Text, nullable=False, comment="AI 生成的洞察报告")
    metrics_json = Column("metrics", JSON, comment="计算指标快照")
