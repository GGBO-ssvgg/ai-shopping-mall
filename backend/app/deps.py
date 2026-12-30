"""
智选商城 · 依赖注入
提供 FastAPI Depends 可用的公共依赖函数。
"""

from typing import Optional

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from database import get_db
from app.services.auth_service import decode_access_token


# Re-export get_db
__all__ = ["get_db", "get_current_user", "get_current_user_id"]


def get_current_user_id(authorization: Optional[str] = Header(None)) -> int | None:
    """
    从 Authorization Header 解析当前用户 ID。
    公开接口可用此依赖——如果没传 Token，返回 None（不报错）。
    """
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization[7:]
    try:
        payload = decode_access_token(token)
        return payload.get("user_id")
    except Exception:
        return None


def get_current_user(db: Session = Depends(get_db), authorization: Optional[str] = Header(None)):
    """
    获取当前登录用户（强制，未登录抛出 401）。
    所有需要登录的接口都应使用此依赖。
    注意：User / UnauthorizedException 的导入放在函数内部，避免循环导入。
    """
    from app.models.user import User
    from app.middleware.error_handler import UnauthorizedException

    user_id = get_current_user_id(authorization)
    if user_id is None:
        raise UnauthorizedException()

    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if user is None:
        raise UnauthorizedException(message="用户不存在或已禁用")

    return user


def get_admin_user(current_user=Depends(get_current_user)):
    """获取当前登录的管理员用户（强制 role=admin，否则 403）。"""
    from app.middleware.error_handler import ForbiddenException

    if current_user.role != "admin":
        raise ForbiddenException(message="仅管理员可访问")
    return current_user


def get_merchant_user(current_user=Depends(get_current_user)):
    """获取当前登录的商家或管理员用户（role=merchant 或 admin，否则 403）。"""
    from app.middleware.error_handler import ForbiddenException

    if current_user.role not in ("merchant", "admin"):
        raise ForbiddenException(message="仅商家或管理员可访问")
    return current_user
