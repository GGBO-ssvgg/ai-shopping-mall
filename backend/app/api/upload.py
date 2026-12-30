"""
智选商城 · 文件上传 API
POST /api/v1/upload     — 上传文件（单文件）
POST /api/v1/upload/batch — 批量上传
POST /api/v1/upload/url — 获取预签名 URL
POST /api/v1/upload/delete — 删除文件
"""

import logging
from typing import List

from fastapi import APIRouter, Depends, UploadFile, File, Query

from app.deps import get_current_user, get_merchant_user
from app.models.user import User
from app.services.minio_service import minio_service
from app.schemas.upload import (
    UploadResult,
    BatchUploadResult,
    FileUrlRequest,
    FileUrlResult,
    FileDeleteRequest,
    BatchDeleteRequest,
)
from app.schemas.common import ApiResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/upload", tags=["文件上传"])


def _check_minio_available():
    """检查 MinIO 是否可用，不可用时返回友好提示。"""
    if not minio_service.available:
        from app.middleware.error_handler import AppException
        raise AppException(
            code=503,
            message="文件存储服务暂不可用，请稍后重试",
            detail={"reason": "MinIO 未连接"},
        )


@router.post("", response_model=ApiResponse[UploadResult])
async def upload_file(
    file: UploadFile = File(..., description="要上传的文件"),
    module: str = Query(default="general", description="模块名（avatar/product/review 等）"),
    current_user: User = Depends(get_current_user),
):
    """
    上传单个文件。

    - **file**: 文件（form-data）
    - **module**: 模块名，用于目录分组（默认 general）
    """
    _check_minio_available()

    file_data = await file.read()
    content_type = file.content_type or "application/octet-stream"

    result = minio_service.upload(
        file_data=file_data,
        file_name=file.filename or "unknown",
        content_type=content_type,
        module=module,
    )

    # 生成预签名 URL
    url = ""
    try:
        url = minio_service.get_url(result["object_name"])
    except Exception:
        pass  # URL 获取失败不阻塞上传结果

    return ApiResponse(
        data=UploadResult(
            objectName=result["object_name"],
            url=url,
            size=result["size"],
            contentType=result["content_type"],
        )
    )


@router.post("/batch", response_model=ApiResponse[BatchUploadResult])
async def upload_files(
    files: List[UploadFile] = File(..., description="要上传的文件列表"),
    module: str = Query(default="general", description="模块名"),
    current_user: User = Depends(get_current_user),
):
    """
    批量上传文件（最多 10 个）。
    """
    _check_minio_available()

    if len(files) > 10:
        from app.middleware.error_handler import ValidationException
        raise ValidationException(message="单次最多上传 10 个文件")

    result = BatchUploadResult()
    for file in files:
        try:
            file_data = await file.read()
            content_type = file.content_type or "application/octet-stream"
            upload_info = minio_service.upload(
                file_data=file_data,
                file_name=file.filename or "unknown",
                content_type=content_type,
                module=module,
            )
            url = ""
            try:
                url = minio_service.get_url(upload_info["object_name"])
            except Exception:
                pass

            result.files.append(
                UploadResult(
                    objectName=upload_info["object_name"],
                    url=url,
                    size=upload_info["size"],
                    contentType=upload_info["content_type"],
                )
            )
            result.success += 1
        except Exception as e:
            logger.error(f"文件 {file.filename} 上传失败: {e}")
            result.failed += 1

    return ApiResponse(data=result)


@router.post("/url", response_model=ApiResponse[FileUrlResult])
async def get_file_url(
    body: FileUrlRequest,
    current_user: User = Depends(get_current_user),
):
    """
    获取文件预签名下载 URL。

    用于前端通过 objectName 获取可访问的文件链接。
    """
    _check_minio_available()

    url = minio_service.get_url(body.objectName, expires=body.expires)
    return ApiResponse(
        data=FileUrlResult(
            objectName=body.objectName,
            url=url,
            expiresIn=body.expires,
        )
    )


@router.post("/delete", response_model=ApiResponse[dict])
async def delete_file(
    body: FileDeleteRequest,
    current_user: User = Depends(get_merchant_user),
):
    """
    删除单个文件（仅商家/管理员可用）。
    """
    _check_minio_available()

    success = minio_service.delete(body.objectName)
    if not success:
        from app.middleware.error_handler import NotFoundException
        raise NotFoundException(message="文件不存在或删除失败")

    return ApiResponse(data={"objectName": body.objectName, "deleted": True})


@router.post("/delete/batch", response_model=ApiResponse[dict])
async def delete_files(
    body: BatchDeleteRequest,
    current_user: User = Depends(get_merchant_user),
):
    """
    批量删除文件（仅商家/管理员可用，最多 100 个）。
    """
    _check_minio_available()

    deleted = minio_service.delete_many(body.objectNames)
    return ApiResponse(data={"deleted": deleted, "total": len(body.objectNames)})
