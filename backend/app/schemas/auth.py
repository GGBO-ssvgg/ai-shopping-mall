"""
智选商城 · 认证相关 Pydantic Schema
所有字段使用 camelCase（与前端对齐），通过 alias 映射 snake_case 数据库列。
"""

from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


# ===== 请求 Schema =====

class RegisterRequest(BaseModel):
    """注册请求"""
    username: str = Field(..., min_length=3, max_length=50, description="登录名")
    password: str = Field(..., min_length=6, max_length=128, description="密码")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    email: Optional[str] = Field(None, max_length=100, description="邮箱")

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("用户名只能包含字母、数字、下划线和连字符")
        return v.strip()


class LoginRequest(BaseModel):
    """登录请求"""
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    """刷新 Token 请求"""
    refreshToken: str = Field(..., min_length=1)


# ===== 响应 Schema =====

class UserBrief(BaseModel):
    """用户简要信息（返回给前端）"""
    id: int
    username: str
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    role: str
    email: Optional[str] = None
    phone: Optional[str] = None
    gender: Optional[str] = None
    createdAt: Optional[datetime] = None

    class Config:
        from_attributes = True


class RegisterData(BaseModel):
    """注册响应数据"""
    userId: int
    username: str


class LoginData(BaseModel):
    """登录响应数据"""
    accessToken: str
    refreshToken: str
    expiresIn: int          # 秒
    user: UserBrief


class TokenData(BaseModel):
    """刷新 Token 响应数据"""
    accessToken: str
    refreshToken: str
    expiresIn: int


class ChangePasswordRequest(BaseModel):
    """修改密码请求"""
    oldPassword: str = Field(..., min_length=1)
    newPassword: str = Field(..., min_length=6, max_length=128)


class UpdateProfileRequest(BaseModel):
    """更新个人资料请求"""
    nickname: Optional[str] = Field(None, max_length=50)
    avatar: Optional[str] = Field(None, max_length=500)
    email: Optional[str] = Field(None, max_length=100)
    gender: Optional[str] = Field(None, pattern=r"^(male|female|other)$")
    phone: Optional[str] = Field(None, max_length=20)
