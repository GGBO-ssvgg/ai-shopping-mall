"""
智选商城 · 统一错误处理
所有异常统一返回 { code, message, detail } 格式。
"""

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException


# ===== 自定义业务异常 =====

class AppException(Exception):
    """业务异常基类，所有业务层异常都应继承此类。"""

    def __init__(self, code: int, message: str, detail: dict | None = None):
        self.code = code
        self.message = message
        self.detail = detail


class NotFoundException(AppException):
    """资源不存在 (404)"""

    def __init__(self, message: str = "资源不存在", detail: dict | None = None):
        super().__init__(code=404, message=message, detail=detail)


class UnauthorizedException(AppException):
    """未登录 (401)"""

    def __init__(self, message: str = "请先登录", detail: dict | None = None):
        super().__init__(code=401, message=message, detail=detail)


class ForbiddenException(AppException):
    """权限不足 (403)"""

    def __init__(self, message: str = "权限不足", detail: dict | None = None):
        super().__init__(code=403, message=message, detail=detail)


class ConflictException(AppException):
    """资源冲突 (409)"""

    def __init__(self, message: str = "资源冲突", detail: dict | None = None):
        super().__init__(code=409, message=message, detail=detail)


class ValidationException(AppException):
    """业务校验失败 (422)"""

    def __init__(self, message: str = "参数校验失败", detail: dict | None = None):
        super().__init__(code=422, message=message, detail=detail)


class DifyException(AppException):
    """Dify 调用失败 (502)"""

    def __init__(self, message: str = "AI 服务异常", detail: dict | None = None):
        super().__init__(code=502, message=message, detail=detail)


# ===== 注册全局异常处理器 =====

def setup_error_handlers(app):
    """注册所有全局异常处理器。"""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return JSONResponse(
            status_code=exc.code,
            content={
                "code": exc.code,
                "message": exc.message,
                "detail": exc.detail,
            },
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": exc.status_code,
                "message": exc.detail,
                "detail": None,
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        errors = []
        for error in exc.errors():
            field = ".".join(str(loc) for loc in error["loc"])
            errors.append({"field": field, "message": error["msg"]})
        return JSONResponse(
            status_code=422,
            content={
                "code": 422,
                "message": "请求参数校验失败",
                "detail": errors,
            },
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        import traceback, logging
        logger = logging.getLogger(__name__)
        logger.error(f"Unhandled exception: {exc}\n{traceback.format_exc()}")
        return JSONResponse(
            status_code=500,
            content={
                "code": 500,
                "message": "服务器内部错误",
                "detail": str(exc),
            },
        )
