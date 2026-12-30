"""
智选商城 · AI 相关 Pydantic 请求/响应 Schema
"""

from datetime import datetime, date
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# =========================================================================
#  Chat 请求
# =========================================================================

class ChatRequest(BaseModel):
    """AI 对话请求"""
    session_id: Optional[int] = Field(None, alias="sessionId")
    message: str = Field(..., min_length=1, max_length=2000)

    class Config:
        populate_by_name = True


class ChatSessionOut(BaseModel):
    """对话会话列表项"""
    id: int
    title: Optional[str] = None
    message_count: Optional[int] = Field(None, alias="messageCount")
    agent_type: Optional[str] = Field(None, alias="agentType")
    created_at: Optional[datetime] = Field(None, alias="createdAt")
    updated_at: Optional[datetime] = Field(None, alias="updatedAt")

    class Config:
        from_attributes = True
        populate_by_name = True


class ChatMessageOut(BaseModel):
    """对话消息"""
    id: int
    role: str
    content: str
    created_at: Optional[datetime] = Field(None, alias="createdAt")

    class Config:
        from_attributes = True
        populate_by_name = True


# =========================================================================
#  Workflow 请求
# =========================================================================

class CopywritingRequest(BaseModel):
    """文案生成请求"""
    product_id: int = Field(..., alias="productId")
    style: str = Field("planting", pattern="^(planting|professional|promo|minimal)$")

    class Config:
        populate_by_name = True


class CopywritingOut(BaseModel):
    """文案生成结果"""
    record_id: Optional[int] = Field(None, alias="recordId")
    title: Optional[str] = None
    short_desc: Optional[str] = Field(None, alias="shortDesc")
    detail_text: Optional[str] = Field(None, alias="detailText")


class ReviewSummaryOut(BaseModel):
    """评价总结"""
    content: str
    keywords: Optional[Dict[str, List[str]]] = None
    cached: bool = False


class CompetitorRequest(BaseModel):
    """竞品分析请求"""
    product_id: int = Field(..., alias="productId")


class CompetitorOut(BaseModel):
    """竞品分析结果"""
    product: Optional[Dict[str, Any]] = None
    competitors: Optional[List[Dict[str, Any]]] = None
    analysis: Optional[str] = None
    price_suggestion: Optional[str] = Field(None, alias="priceSuggestion")


class InsightRequest(BaseModel):
    """运营洞察请求"""
    date_range_start: date = Field(..., alias="dateRangeStart")
    date_range_end: date = Field(..., alias="dateRangeEnd")

    class Config:
        populate_by_name = True


class InsightOut(BaseModel):
    """运营洞察结果"""
    report_id: Optional[int] = Field(None, alias="reportId")
    content: str
    metrics: Optional[Dict[str, Any]] = None
