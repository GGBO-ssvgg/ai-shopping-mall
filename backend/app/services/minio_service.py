"""
智选商城 · MinIO 文件服务
文件上传 / 下载（预签名URL）/ 删除。
MinIO 不可用时自动降级，不阻塞业务。
"""

import uuid
import logging
import urllib3
from io import BytesIO
from datetime import timedelta
from typing import Optional

from minio import Minio
from minio.error import S3Error

from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# 允许上传的文件类型
ALLOWED_EXTENSIONS = {
    "image": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".svg"},
    "video": {".mp4", ".avi", ".mov", ".wmv", ".flv"},
    "document": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv"},
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


class MinioService:
    """MinIO 文件服务（单例）"""

    _instance: Optional["MinioService"] = None
    _client: Optional[Minio] = None
    _available: bool = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_client()
        return cls._instance

    def _init_client(self):
        """初始化 MinIO 客户端，失败则标记不可用。"""
        try:
            # 带连接超时的 HTTP 客户端，避免 MinIO 未启动时无限等待
            http_client = urllib3.PoolManager(
                timeout=urllib3.Timeout(connect=3.0, read=5.0),
                maxsize=10,
                retries=0,
            )
            self._client = Minio(
                settings.MINIO_ENDPOINT,
                access_key=settings.MINIO_ACCESS_KEY,
                secret_key=settings.MINIO_SECRET_KEY,
                secure=settings.MINIO_SECURE,
                http_client=http_client,
            )
            # 确保 bucket 存在
            if not self._client.bucket_exists(settings.MINIO_BUCKET):
                self._client.make_bucket(settings.MINIO_BUCKET)
                logger.info(f"📦 创建 MinIO Bucket: {settings.MINIO_BUCKET}")

            self._available = True
            settings.MINIO_ENABLED = True
            logger.info(f"✅ MinIO 连接成功: {settings.MINIO_ENDPOINT}")
        except Exception as e:
            self._available = False
            settings.MINIO_ENABLED = False
            logger.warning(f"⚠️ MinIO 不可用，文件上传将降级: {e}")

    @property
    def available(self) -> bool:
        return self._available and settings.MINIO_ENABLED

    def upload(
        self,
        file_data: bytes,
        file_name: str,
        content_type: str = "application/octet-stream",
        module: str = "general",
    ) -> dict:
        """
        上传文件到 MinIO。

        Args:
            file_data: 文件二进制数据
            file_name: 原始文件名（用于提取扩展名）
            content_type: MIME 类型
            module: 模块名（用于目录分组，如 avatar/product/review）

        Returns:
            {"object_name": str, "size": int, "content_type": str}
        """
        self._validate_file(file_data, file_name)

        # 生成唯一文件名
        ext = self._get_extension(file_name)
        object_name = f"{module}/{uuid.uuid4().hex}{ext}"

        try:
            result = self._client.put_object(
                bucket_name=settings.MINIO_BUCKET,
                object_name=object_name,
                data=BytesIO(file_data),
                length=len(file_data),
                content_type=content_type,
            )
            logger.info(f"📤 文件上传成功: {object_name} ({len(file_data)} bytes)")
            return {
                "object_name": object_name,
                "size": len(file_data),
                "content_type": content_type,
                "etag": result.etag,
            }
        except S3Error as e:
            logger.error(f"❌ MinIO 上传失败: {e}")
            raise RuntimeError(f"文件上传失败: {e}")

    def get_url(self, object_name: str, expires: int = 3600) -> str:
        """
        获取文件访问 URL。

        如果配置了 MINIO_PUBLIC_URL（Docker 部署），返回通过 Nginx 代理的相对路径。
        否则返回 MinIO 预签名 URL（本地开发模式）。

        Args:
            object_name: 文件对象名
            expires: 过期时间（秒），仅预签名模式有效

        Returns:
            文件访问 URL 字符串
        """
        import os
        public_url = os.getenv("MINIO_PUBLIC_URL", "")
        if public_url:
            # Docker 部署模式：通过 Nginx 代理访问，bucket 已设为公开读取
            return f"{public_url}/{object_name}"

        # 本地开发模式：使用预签名 URL
        try:
            url = self._client.presigned_get_object(
                bucket_name=settings.MINIO_BUCKET,
                object_name=object_name,
                expires=timedelta(seconds=expires),
            )
            return url
        except S3Error as e:
            logger.error(f"❌ 生成预签名 URL 失败: {e}")
            raise RuntimeError(f"获取文件链接失败: {e}")

    def delete(self, object_name: str) -> bool:
        """
        删除 MinIO 上的文件。

        Returns:
            是否删除成功
        """
        try:
            self._client.remove_object(
                bucket_name=settings.MINIO_BUCKET,
                object_name=object_name,
            )
            logger.info(f"🗑️ 文件已删除: {object_name}")
            return True
        except S3Error as e:
            logger.error(f"❌ 删除文件失败: {e}")
            return False

    def delete_many(self, object_names: list[str]) -> int:
        """
        批量删除文件。

        Returns:
            成功删除的数量
        """
        success = 0
        for name in object_names:
            if self.delete(name):
                success += 1
        return success

    @staticmethod
    def _validate_file(file_data: bytes, file_name: str):
        """校验文件类型和大小。"""
        if len(file_data) > MAX_FILE_SIZE:
            raise ValueError(f"文件大小超过限制（最大 {MAX_FILE_SIZE // 1024 // 1024} MB）")

        ext = MinioService._get_extension(file_name)
        allowed = set().union(*ALLOWED_EXTENSIONS.values())
        if ext not in allowed:
            raise ValueError(f"不支持的文件类型: {ext}")

    @staticmethod
    def _get_extension(file_name: str) -> str:
        """提取文件扩展名（小写，含点号）。"""
        if "." in file_name:
            return "." + file_name.rsplit(".", 1)[-1].lower()
        return ""


# 全局单例
minio_service = MinioService()
