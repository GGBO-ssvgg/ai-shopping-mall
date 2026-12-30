"""
智选商城 · 收货地址 ORM 模型
"""

from sqlalchemy import Column, Integer, String, SmallInteger, ForeignKey
from app.models.base import BaseModel


class Address(BaseModel):
    """收货地址表"""

    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, autoincrement=True, comment="地址ID")
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="用户ID")
    receiver_name = Column(String(50), nullable=False, comment="收件人")
    phone = Column(String(20), nullable=False, comment="手机号")
    province = Column(String(20), nullable=False, comment="省")
    city = Column(String(20), nullable=False, comment="市")
    district = Column(String(20), nullable=False, comment="区")
    detail = Column(String(200), nullable=False, comment="详细地址")
    is_default = Column(SmallInteger, default=0, comment="是否默认 1=是")

    def __repr__(self):
        return f"<Address(id={self.id}, user_id={self.user_id}, default={self.is_default})>"
