import datetime
import os
import uuid
from collections.abc import Generator
from typing import Any

from fastapi import APIRouter, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlmodel import func, select
from starlette.background import BackgroundTask

from app.api.deps import CurrentUser, MinioDep, SessionDep
from app.api.routes.cvs.file_service import (
    close_minio_response,
    delete_file,
    download_file,
    list_all_files,
)
from app.models.cv import Cv, CvCreate, CvPublic, CvsPublic, CvUpdate
from app.models.models import Message

router = APIRouter(prefix="/cvs", tags=["cvs"])


@router.get("/", response_model=CvsPublic)
def read_cvs(
    session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100
) -> Any:
    """
    Retrieve cvs.
    """

    count_statement = (
        select(func.count()).select_from(Cv).where(Cv.user_id == current_user.id)
    )
    count = session.exec(count_statement).one()
    statement = (
        select(Cv).where(Cv.user_id == current_user.id).offset(skip).limit(limit)
    )
    cvs = session.exec(statement).all()

    return CvsPublic(data=cvs, count=count)


@router.get("/{id}", response_model=CvPublic)
def read_cv(session: SessionDep, current_user: CurrentUser, id: uuid.UUID) -> Any:
    """
    Get cv by ID.
    """
    cv = session.get(Cv, id)
    if not cv:
        raise HTTPException(status_code=404, detail="Cv not found")
    if not current_user.is_superuser and (cv.user_id != current_user.id):
        raise HTTPException(status_code=400, detail="Not enough permissions")
    return cv


@router.post("/", response_model=CvPublic)
def create_cv(
    *, session: SessionDep, current_user: CurrentUser, cv_in: CvCreate
) -> Any:
    """
    Create new cv.
    """
    cv = Cv.model_validate(cv_in, update={"user_id": current_user.id})
    session.add(cv)
    session.commit()
    session.refresh(cv)
    return cv


@router.put("/{id}", response_model=CvPublic)
def update_cv(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    id: uuid.UUID,
    cv_in: CvUpdate,
) -> Any:
    """
    Update an cv.
    """
    cv = session.get(Cv, id)
    if not cv:
        raise HTTPException(status_code=404, detail="Cv not found")
    if not current_user.is_superuser and (cv.user_id != current_user.id):
        raise HTTPException(status_code=400, detail="Not enough permissions")
    update_dict = cv_in.model_dump(exclude_unset=True)
    update_dict["updated_at"] = datetime.datetime.now()
    cv.sqlmodel_update(update_dict)
    session.add(cv)
    session.commit()
    session.refresh(cv)
    return cv


@router.delete("/{id}")
def delete_cv(session: SessionDep, current_user: CurrentUser, id: uuid.UUID) -> Message:
    """
    Delete an cv.
    """
    cv = session.get(Cv, id)
    if not cv:
        raise HTTPException(status_code=404, detail="Cv not found")
    if not current_user.is_superuser and (cv.user_id != current_user.id):
        raise HTTPException(status_code=400, detail="Not enough permissions")
    session.delete(cv)
    session.commit()
    return Message(message="Item deleted successfully")


# Files routes
@router.post("/files/upload", response_model=Any)
def upload_cv_file(
    *, current_user: CurrentUser, minio_client: MinioDep, file: UploadFile
) -> Any:
    """
    Upload a cv file.
    """

    does_bucket_exist = minio_client.bucket_exists(str(current_user.id))
    if not does_bucket_exist:
        minio_client.make_bucket(str(current_user.id))
    file_name = str(uuid.uuid4()).split("-")[0] + "-" + (file.filename or "unknown")
    minio_client.put_object(
        bucket_name=str(current_user.id),
        object_name=file_name,
        data=file.file,
        length=file.size,
        content_type=file.content_type,
    )
    return file_name


@router.get("/files/list", response_model=Any)
def list_cv_files(*, current_user: CurrentUser, minio_client: MinioDep) -> Any:
    """
    List all cv files.
    """
    return list_all_files(minio_client, str(current_user.id))


@router.get("/files/{file_name}/download")
def download_cv_file(
    *, current_user: CurrentUser, minio_client: MinioDep, file_name: str
) -> Any:
    """
    Download a cv file.
    """
    try:
        response = download_file(minio_client, str(current_user.id), file_name)
        if response is None:
            raise HTTPException(status_code=404, detail="File not found")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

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

    return StreamingResponse(
        chunk_iter(),
        media_type=content_type,
        headers=headers,
        # Ensure the MinIO HTTPResponse is closed after the response finishes
        background=BackgroundTask(close_minio_response, response),
    )


@router.delete("/files/{file_name}")
def delete_cv_file(
    *, current_user: CurrentUser, minio_client: MinioDep, file_name: str
) -> Any:
    """
    Delete a cv file.
    """
    return delete_file(minio_client, str(current_user.id), file_name)
