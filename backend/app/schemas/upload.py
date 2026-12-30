"""
智选商城 · 文件上传 Schema
"""

from typing import Optional
from pydantic import BaseModel, Field


class UploadResult(BaseModel):
    """单文件上传结果"""
    objectName: str = Field(..., description="MinIO 对象名")
    url: str = Field("", description="预签名访问 URL")
    size: int = Field(..., description="文件大小（字节）")
    contentType: str = Field("", description="MIME 类型")


class BatchUploadResult(BaseModel):
    """批量上传结果"""
    files: list[UploadResult] = Field(default_factory=list)
    success: int = 0
    failed: int = 0


class FileUrlRequest(BaseModel):
    """获取文件 URL 请求"""
    objectName: str = Field(..., description="MinIO 对象名")
    expires: int = Field(default=3600, ge=60, le=86400, description="过期时间（秒）")


class FileUrlResult(BaseModel):
    """文件 URL 响应"""
    objectName: str
    url: str
    expiresIn: int


class FileDeleteRequest(BaseModel):
    """删除文件请求"""
    objectName: str = Field(..., description="要删除的 MinIO 对象名")


class BatchDeleteRequest(BaseModel):
    """批量删除请求"""
    objectNames: list[str] = Field(..., min_length=1, max_length=100, description="要删除的对象名列表")
