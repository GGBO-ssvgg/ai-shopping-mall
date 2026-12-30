"""
智选商城 · 认证服务
注册、登录、JWT 签发/校验、密码哈希。
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
import jwt
from sqlalchemy.orm import Session

from config import get_settings
from app.models.user import User
from app.middleware.error_handler import (
    ConflictException,
    UnauthorizedException,
    ValidationException,
)

settings = get_settings()

# ===== 密码哈希 =====

def hash_password(password: str) -> str:
    """使用 bcrypt 对密码进行哈希处理。"""
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(rounds=12),
    ).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码是否匹配。"""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8"),
    )


# ===== JWT 签发与校验 =====

def create_access_token(user_id: int, role: str) -> str:
    """签发 Access Token（2 小时有效）。"""
    now = datetime.now(timezone.utc)
    payload = {
        "user_id": user_id,
        "role": role,
        "type": "access",
        "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        "iat": now,
        "jti": uuid.uuid4().hex,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def create_refresh_token(user_id: int) -> str:
    """签发 Refresh Token（7 天有效）。"""
    now = datetime.now(timezone.utc)
    payload = {
        "user_id": user_id,
        "type": "refresh",
        "exp": now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        "iat": now,
        "jti": uuid.uuid4().hex,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def decode_access_token(token: str) -> dict:
    """解码 Access Token，如果无效或过期则抛出异常。"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        if payload.get("type") != "access":
            raise UnauthorizedException(message="Token 类型错误")
        return payload
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException(message="Token 已过期，请重新登录")
    except jwt.InvalidTokenError:
        raise UnauthorizedException(message="Token 无效")


def decode_refresh_token(token: str) -> dict:
    """解码 Refresh Token。"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        if payload.get("type") != "refresh":
            raise UnauthorizedException(message="Token 类型错误")
        return payload
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException(message="Refresh Token 已过期，请重新登录")
    except jwt.InvalidTokenError:
        raise UnauthorizedException(message="Refresh Token 无效")


# ===== 注册/登录 =====

def register_user(
    db: Session,
    username: str,
    password: str,
    nickname: Optional[str] = None,
    email: Optional[str] = None,
) -> User:
    """注册新用户，默认角色为 buyer。"""
    # 检查用户名是否已存在
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        raise ConflictException(message="用户名已存在")

    # 检查邮箱是否已存在
    if email:
        email_existing = db.query(User).filter(User.email == email).first()
        if email_existing:
            raise ConflictException(message="邮箱已被注册")

    user = User(
        username=username,
        password_hash=hash_password(password),
        role="buyer",
        nickname=nickname or username,
        email=email,
        is_active=1,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(
    db: Session,
    username: str,
    password: str,
) -> tuple[str, str, User]:
    """用户登录，返回 (access_token, refresh_token, user)。"""
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise UnauthorizedException(message="用户名或密码错误")

    if not user.is_active:
        raise UnauthorizedException(message="账号已被禁用，请联系管理员")

    if not verify_password(password, user.password_hash):
        raise UnauthorizedException(message="用户名或密码错误")

    access_token = create_access_token(user.id, user.role)
    refresh_token = create_refresh_token(user.id)

    return access_token, refresh_token, user


def refresh_access_token(db: Session, refresh_token_str: str) -> tuple[str, str]:
    """使用 Refresh Token 换取新的 Access Token 对。"""
    payload = decode_refresh_token(refresh_token_str)
    user_id = payload["user_id"]

    # 检查用户是否仍然存在且活跃
    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not user:
        raise UnauthorizedException(message="用户不存在或已禁用")

    new_access = create_access_token(user.id, user.role)
    new_refresh = create_refresh_token(user.id)

    return new_access, new_refresh


def change_password(
    db: Session,
    user: User,
    old_password: str,
    new_password: str,
) -> None:
    """修改密码。"""
    if not verify_password(old_password, user.password_hash):
        raise ValidationException(message="原密码错误")

    user.password_hash = hash_password(new_password)
    db.commit()
