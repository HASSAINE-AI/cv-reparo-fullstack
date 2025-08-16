from fastapi import HTTPException, UploadFile
from minio import Minio
from minio.datatypes import BaseHTTPResponse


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


def download_file(
    minio_client: Minio, bucket_name: str, file_name: str
) -> BaseHTTPResponse | None:
    try:
        return minio_client.get_object(bucket_name, file_name)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def list_all_files(minio_client: Minio, bucket_name: str) -> list[str] | None:
    try:
        objects = minio_client.list_objects(bucket_name)
        return [
            {
                "name": obj.object_name,
                "size": obj.size,
                "last_modified": obj.last_modified,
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


def close_minio_response(resp):
    try:
        resp.close()  # closes the HTTPResponse / file descriptor
    finally:
        resp.release_conn()  # returns connection to urllib3's pool
