"""
智选商城 · User ORM 模型
"""

from sqlalchemy import Column, Integer, String, Enum, SmallInteger
from app.models.base import BaseModel


class User(BaseModel):
    """用户表"""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="用户ID")
    username = Column(String(50), unique=True, nullable=False, comment="登录名")
    password_hash = Column(String(255), nullable=False, comment="bcrypt 密码哈希")
    role = Column(
        Enum("buyer", "merchant", "admin", name="user_role"),
        nullable=False,
        default="buyer",
        comment="角色",
    )
    avatar = Column(String(500), comment="MinIO 头像路径")
    nickname = Column(String(50), comment="昵称")
    phone = Column(String(20), comment="手机号")
    email = Column(String(100), comment="邮箱")
    gender = Column(
        Enum("male", "female", "other", name="user_gender"),
        comment="性别",
    )
    is_active = Column(SmallInteger, default=1, comment="是否启用 (1=是, 0=否)")

    def __repr__(self):
        return f"<User(id={self.id}, username={self.username!r}, role={self.role!r})>"
