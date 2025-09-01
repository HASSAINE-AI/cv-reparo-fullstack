import os
from collections.abc import Generator
from typing import Any

from fastapi import HTTPException, UploadFile
from minio import Minio  # type: ignore
from minio.datatypes import BaseHTTPResponse  # type: ignore


def upload_file(minio_client: Minio, bucket_name: str, file: UploadFile) -> str | None:
    try:
        does_bucket_exist = minio_client.bucket_exists(bucket_name)
        if not does_bucket_exist:
            minio_client.make_bucket(bucket_name)

        minio_client.put_object(
            bucket_name=bucket_name,
            object_name=file.filename,
            data=file.file,
            length=file.size,
            content_type=file.content_type,
        )
        return file.filename
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def get_file_object(
    minio_client: Minio, bucket_name: str, file_name: str
) -> BaseHTTPResponse | None:
    try:
        return minio_client.get_object(bucket_name, file_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def download_file(
    minio_client: Minio, bucket_name: str, file_name: str
) -> tuple[Generator[bytes, None, None], str, dict[str, str]]:
    try:
        response = get_file_object(minio_client, bucket_name, file_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    if response is None:
        raise HTTPException(status_code=404, detail="File not found")

        # Pull headers from MinIO response (fall back to sane defaults)
    content_type = response.getheader("Content-Type") or "application/octet-stream"
    content_len = response.getheader("Content-Length")
    filename = os.path.basename(file_name) or "download"

    # Stream generator from MinIO response
    def chunk_iter() -> Generator[bytes, None, None]:
        if response and hasattr(response, "stream"):
            yield from response.stream(32 * 1024)
        else:
            yield b""

    headers = {
        "Content-Disposition": f'attachment; filename="{filename}"',
    }
    if content_len:
        headers["Content-Length"] = content_len

    return chunk_iter(), content_type, headers


def list_all_files(
    minio_client: Minio, bucket_name: str
) -> list[dict[str, Any]] | None:
    try:
        objects = minio_client.list_objects(bucket_name)
        return [
            {
                "name": obj.object_name,
                "size": obj.size,
                "last_modified": obj.last_modified,
                "content_type": obj.content_type,
            }
            for obj in objects
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def delete_file(minio_client: Minio, bucket_name: str, file_name: str) -> bool:
    try:
        minio_client.remove_object(bucket_name, file_name)
        return True
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def close_minio_response(resp: BaseHTTPResponse) -> None:
    try:
        resp.close()  # closes the HTTPResponse / file descriptor
    finally:
        resp.release_conn()  # returns connection to urllib3's pool
