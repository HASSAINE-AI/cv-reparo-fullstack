import datetime
import uuid
from typing import Annotated, Any

from app.cvs.improve import generate_cv_context, improve_cv as improve_cv_agent
from app.cvs.agents.types import CVContext
from fastapi import APIRouter, HTTPException, UploadFile, Body, Form
from pydantic import BaseModel
import tempfile
import os
from fastapi.responses import StreamingResponse
from sqlmodel import func, select

from app.api.deps import CurrentUser, MinioDep, SessionDep
from app.api.routes.cvs.file_service import (
    delete_file,
    download_file,
    list_all_files,
)
from app.models.cv import (
    Cv,
    CvCreate,
    CvPublic,
    CvPublicWithUser,
    CvsPublic,
    CvUpdate,
)
from app.models.models import Message, User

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


@router.get("/{id}", response_model=CvPublicWithUser)
def read_cv(session: SessionDep, current_user: CurrentUser, id: uuid.UUID) -> Any:
    """
    Get cv by ID.
    """
    # Get CV first, then get user data
    cv = session.get(Cv, id)
    if not cv:
        raise HTTPException(status_code=404, detail="Cv not found")

    user = session.get(User, cv.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not current_user.is_superuser and (cv.user_id != current_user.id):
        raise HTTPException(status_code=400, detail="Not enough permissions")

    # Create CvPublicWithUser with user data
    cv_with_user = CvPublicWithUser(
        id=cv.id,
        name=cv.name,
        description=cv.description,
        content=cv.content,
        user_id=cv.user_id,
        user=user,
    )

    return cv_with_user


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
    print("cv_in", cv_in)
    cv = session.get(Cv, id)
    if not cv:
        raise HTTPException(status_code=404, detail="Cv not found")
    if not current_user.is_superuser and (cv.user_id != current_user.id):
        raise HTTPException(status_code=400, detail="Not enough permissions")
    update_dict = cv_in.model_dump(exclude_unset=True)
    print("update_dict", update_dict)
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
@router.post("/files/upload")
def upload_cv_file(
    *,
    current_user: CurrentUser,
    minio_client: MinioDep,
    file: UploadFile,
    cv_id: Annotated[str, Form()],
) -> Any:
    """
    Upload a cv file.
    """

    does_bucket_exist = minio_client.bucket_exists(str(current_user.id))
    if not does_bucket_exist:
        minio_client.make_bucket(str(current_user.id))
    file_name = cv_id + "-" + (file.filename or "unknown")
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


@router.get("/files/list/{cv_id}")
def list_cv_files_by_id(
    *, current_user: CurrentUser, minio_client: MinioDep, cv_id: str
) -> list[dict[str, Any]]:
    """
    List all cv files by cv id.
    """
    try:
        user_files = list_all_files(minio_client, str(current_user.id))
        if user_files is None:
            return []
        cv_files = [file for file in user_files if file["name"].startswith(cv_id)]
        return cv_files
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/files/{file_name}/download")
def download_cv_file(
    *, current_user: CurrentUser, minio_client: MinioDep, file_name: str
) -> StreamingResponse:
    """
    Download a cv file.
    """
    try:
        iterator, content_type, headers = download_file(
            minio_client, str(current_user.id), file_name
        )
        return StreamingResponse(iterator, media_type=content_type, headers=headers)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/files/{file_name}")
def delete_cv_file(
    *, current_user: CurrentUser, minio_client: MinioDep, file_name: str
) -> Any:
    """
    Delete a cv file.
    """
    return delete_file(minio_client, str(current_user.id), file_name)


@router.post("/improve/context/{cv_id}", response_model=CVContext)
async def improve_cv(
    *, session: SessionDep, cv_id: str
) -> Any:
    """
    Improve a cv.
    """
    cv = session.get(Cv, cv_id)
    if not cv:
        raise HTTPException(status_code=404, detail="Cv not found")
    return await generate_cv_context(cv.content)

class ImproveMarkdownBody(BaseModel):
    file_name: str
    cv_context: CVContext | None = None


@router.post("/improve/markdown/{cv_id}", response_model=str)
async def improve_cv_markdown(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    minio_client: MinioDep,
    cv_id: str,
    body: ImproveMarkdownBody,
) -> Any:
    """
    Download the user's file from MinIO, feed it to the AI improver with context,
    and return the improved markdown text.
    """
    cv = session.get(Cv, cv_id)
    if not cv:
        raise HTTPException(status_code=404, detail="Cv not found")

    # Build context from stored CV content
    if body.cv_context is None:
        cv_context = await generate_cv_context(cv.content)
    else:
        cv_context = body.cv_context

    # Download file from MinIO and write to a temporary file path
    iterator, content_type, _ = download_file(
        minio_client, str(current_user.id), body.file_name
    )

    suffix = os.path.splitext(body.file_name)[1] or ".pdf"
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
            for chunk in iterator:
                tmp.write(chunk)

        # Improve the CV by providing the local file path to the agent
        improved_md = await improve_cv_agent(
            pdf_path=tmp_path,
            cv_context=cv_context
        )
        return improved_md
    finally:
        # Cleanup temp file
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except Exception:
                pass
    