"""
智选商城 · 用户服务（收货地址）
"""

from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.address import Address
from app.schemas.address import AddressCreate, AddressUpdate, AddressOut


class UserService:
    """用户相关服务，目前主要负责收货地址 CRUD"""

    @staticmethod
    def list_addresses(db: Session, user_id: int) -> List[AddressOut]:
        """获取用户地址列表，默认地址排在最前"""
        addresses = (
            db.query(Address)
            .filter(Address.user_id == user_id)
            .order_by(Address.is_default.desc(), Address.created_at.desc())
            .all()
        )
        return [AddressOut.model_validate(a) for a in addresses]

    @staticmethod
    def create_address(db: Session, user_id: int, data: AddressCreate) -> AddressOut:
        """新增地址
        如果 is_default=True，先把该用户其他地址设为非默认。
        """
        if data.isDefault:
            db.query(Address).filter(Address.user_id == user_id).update(
                {"is_default": 0}, synchronize_session=False
            )

        addr = Address(
            user_id=user_id,
            receiver_name=data.receiverName,
            phone=data.phone,
            province=data.province,
            city=data.city,
            district=data.district,
            detail=data.detail,
            is_default=1 if data.isDefault else 0,
        )
        db.add(addr)
        db.commit()
        db.refresh(addr)
        return AddressOut.model_validate(addr)

    @staticmethod
    def update_address(
        db: Session, user_id: int, address_id: int, data: AddressUpdate
    ) -> AddressOut:
        """编辑地址"""
        addr = db.query(Address).filter(
            and_(Address.id == address_id, Address.user_id == user_id)
        ).first()
        if not addr:
            raise ValueError("地址不存在")

        if data.isDefault and not addr.is_default:
            db.query(Address).filter(Address.user_id == user_id).update(
                {"is_default": 0}, synchronize_session=False
            )

        addr.receiver_name = data.receiverName
        addr.phone = data.phone
        addr.province = data.province
        addr.city = data.city
        addr.district = data.district
        addr.detail = data.detail
        addr.is_default = 1 if data.isDefault else 0

        db.commit()
        db.refresh(addr)
        return AddressOut.model_validate(addr)

    @staticmethod
    def delete_address(db: Session, user_id: int, address_id: int):
        """删除地址"""
        addr = db.query(Address).filter(
            and_(Address.id == address_id, Address.user_id == user_id)
        ).first()
        if not addr:
            raise ValueError("地址不存在")
        db.delete(addr)
        db.commit()

    @staticmethod
    def set_default_address(db: Session, user_id: int, address_id: int) -> AddressOut:
        """设为默认地址"""
        addr = db.query(Address).filter(
            and_(Address.id == address_id, Address.user_id == user_id)
        ).first()
        if not addr:
            raise ValueError("地址不存在")

        db.query(Address).filter(Address.user_id == user_id).update(
            {"is_default": 0}, synchronize_session=False
        )
        addr.is_default = 1
        db.commit()
        db.refresh(addr)
        return AddressOut.model_validate(addr)
