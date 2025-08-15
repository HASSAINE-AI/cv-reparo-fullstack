import uuid
from typing import Any

from app.models.cv import Cv
from fastapi import APIRouter, HTTPException
from sqlmodel import func, select

from app.api.deps import CurrentUser, SessionDep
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
            select(func.count())
            .select_from(Cv)
            .where(Cv.user_id == current_user.id)
        )
    count = session.exec(count_statement).one()
    statement = (
            select(Cv)
            .where(Cv.user_id == current_user.id)
            .offset(skip)
            .limit(limit)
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
    cv.sqlmodel_update(update_dict)
    session.add(cv)
    session.commit()
    session.refresh(cv)
    return cv


@router.delete("/{id}")
def delete_cv(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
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
