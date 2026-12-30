"""
智选商城 · 公共 Pydantic Schema
统一的分页、错误响应、通用工具 Schema。
"""

from typing import Any, Generic, TypeVar, Optional
from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """统一成功响应"""
    code: int = 200
    message: str = "ok"
    data: Optional[T] = None


class ListData(BaseModel, Generic[T]):
    """分页列表数据"""
    items: list[T] = Field(default_factory=list)
    total: int = 0
    page: int = 1
    pageSize: int = 20


class ApiListResponse(BaseModel, Generic[T]):
    """统一分页响应"""
    code: int = 200
    message: str = "ok"
    data: ListData[T] = Field(default_factory=ListData)


class ErrorDetail(BaseModel):
    """字段级错误详情"""
    field: str = ""
    message: str = ""


class ApiErrorResponse(BaseModel):
    """统一错误响应"""
    code: int
    message: str
    detail: Optional[Any] = None


class HealthStatus(BaseModel):
    """健康检查各项状态"""
    mysql: dict
    redis: dict
    minio: dict
    dify: dict


class PaginationParams(BaseModel):
    """分页请求参数"""
    page: int = Field(default=1, ge=1, alias="pageNum")
    pageSize: int = Field(default=20, ge=1, le=100, alias="pageSize")

    class Config:
        populate_by_name = True
