"""
智选商城 · 认证 API 路由
POST /auth/register, POST /auth/login, POST /auth/refresh, GET /auth/me
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from app.deps import get_current_user
from app.models.user import User
from app.services import auth_service
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    RefreshRequest,
    RegisterData,
    LoginData,
    TokenData,
    UserBrief,
    ChangePasswordRequest,
    UpdateProfileRequest,
)
from app.schemas.common import ApiResponse

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=ApiResponse[RegisterData], status_code=201)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    """🌐 用户注册（默认角色 buyer）"""
    user = auth_service.register_user(
        db=db,
        username=body.username,
        password=body.password,
        nickname=body.nickname,
        email=body.email,
    )
    return ApiResponse(
        code=201,
        message="注册成功",
        data=RegisterData(userId=user.id, username=user.username),
    )


@router.post("/login", response_model=ApiResponse[LoginData])
def login(body: LoginRequest, db: Session = Depends(get_db)):
    """🌐 用户登录"""
    access_token, refresh_token, user = auth_service.login_user(
        db=db,
        username=body.username,
        password=body.password,
    )
    return ApiResponse(
        code=200,
        message="ok",
        data=LoginData(
            accessToken=access_token,
            refreshToken=refresh_token,
            expiresIn=auth_service.settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserBrief(
                id=user.id,
                username=user.username,
                nickname=user.nickname,
                avatar=user.avatar,
                role=user.role,
                email=user.email,
                phone=user.phone,
                gender=user.gender,
                createdAt=user.created_at,
            ),
        ),
    )


@router.post("/refresh", response_model=ApiResponse[TokenData])
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    """🌐 刷新 Token"""
    new_access, new_refresh = auth_service.refresh_access_token(
        db=db,
        refresh_token_str=body.refreshToken,
    )
    return ApiResponse(
        code=200,
        message="ok",
        data=TokenData(
            accessToken=new_access,
            refreshToken=new_refresh,
            expiresIn=auth_service.settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        ),
    )


@router.get("/me", response_model=ApiResponse[UserBrief])
def get_me(current_user: User = Depends(get_current_user)):
    """🔒 获取当前登录用户信息"""
    return ApiResponse(
        code=200,
        message="ok",
        data=UserBrief(
            id=current_user.id,
            username=current_user.username,
            nickname=current_user.nickname,
            avatar=current_user.avatar,
            role=current_user.role,
            email=current_user.email,
            phone=current_user.phone,
            gender=current_user.gender,
            createdAt=current_user.created_at,
        ),
    )


@router.put("/password", response_model=ApiResponse)
def update_password(
    body: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """🔒 修改密码"""
    auth_service.change_password(
        db=db,
        user=current_user,
        old_password=body.oldPassword,
        new_password=body.newPassword,
    )
    return ApiResponse(code=200, message="密码修改成功")


@router.put("/profile", response_model=ApiResponse[UserBrief])
def update_profile(
    body: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """🔒 更新个人资料"""
    if body.nickname is not None:
        current_user.nickname = body.nickname
    if body.avatar is not None:
        current_user.avatar = body.avatar
    if body.email is not None:
        # 检查邮箱唯一性
        existing = db.query(User).filter(
            User.email == body.email, User.id != current_user.id
        ).first()
        if existing:
            from app.middleware.error_handler import ConflictException
            raise ConflictException(message="邮箱已被其他用户使用")
        current_user.email = body.email
    if body.gender is not None:
        current_user.gender = body.gender
    if body.phone is not None:
        current_user.phone = body.phone

    db.commit()
    db.refresh(current_user)

    return ApiResponse(
        code=200,
        message="ok",
        data=UserBrief(
            id=current_user.id,
            username=current_user.username,
            nickname=current_user.nickname,
            avatar=current_user.avatar,
            role=current_user.role,
            email=current_user.email,
            phone=current_user.phone,
            gender=current_user.gender,
            createdAt=current_user.created_at,
        ),
    )
