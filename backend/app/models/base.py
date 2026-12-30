"""
智选商城 · ORM 基类
提供所有模型的公共字段和工具方法。
"""

from datetime import datetime
from sqlalchemy import Column, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class TimestampMixin:
    """时间戳混入类，为模型自动添加 created_at 和 updated_at 字段。"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
        comment="创建时间",
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="更新时间",
    )


class BaseModel(Base, TimestampMixin):
    """所有模型的抽象基类。"""

    __abstract__ = True

    def to_dict(self) -> dict:
        """将 ORM 实例转为字典（snake_case 字段名）。"""
        return {
            c.name: getattr(self, c.name)
            for c in self.__table__.columns
        }
