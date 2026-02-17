from datetime import timedelta
from minio import Minio
from urllib.parse import urlparse, urlunparse
import time
import logging

from app.infrastructure.config import settings


logger = logging.getLogger(__name__)


minio_internal_service = Minio(
            settings.MINIO_INTERNAL_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
minio_public_service = Minio(
            settings.MINIO_PUBLIC_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
            region="us-east-1"
        )


def ensure_bucket() -> None:
    # подождём minio, иначе на старте часто race condition
    for i in range(60):
        try:
            if not minio_internal_service.bucket_exists(settings.MINIO_BUCKET):
                minio_internal_service.make_bucket(settings.MINIO_BUCKET)
                logger.info("MinIO bucket created: %s", settings.MINIO_BUCKET)
            else:
                logger.info("MinIO bucket exists: %s", settings.MINIO_BUCKET)
            return
        except Exception as e:
            logger.warning("MinIO not ready yet (%s/60): %s", i + 1, e)
            time.sleep(1)

    raise RuntimeError("MinIO bucket ensure failed after 60s")


def presign_put(object_name: str) -> str:
    url = minio_public_service.presigned_put_object(
        settings.MINIO_BUCKET,
        object_name,
        expires=timedelta(seconds=settings.MINIO_PRESIGN_EXPIRES),
    )

    return url
