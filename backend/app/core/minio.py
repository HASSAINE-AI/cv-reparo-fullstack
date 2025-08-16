from minio import Minio

from app.core.config import settings

minio_client = None

# Create MinIO client with configuration from settings
minio_client = Minio(
    settings.MINIO_ENDPOINT,
    access_key=settings.MINIO_ROOT_USER,
    secret_key=settings.MINIO_ROOT_PASSWORD,
    secure=not settings.is_local,  # Use HTTP instead of HTTPS for local development
)


def get_minio_client() -> Minio:
    return minio_client
