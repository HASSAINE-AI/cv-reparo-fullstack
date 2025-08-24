import datetime
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Text
from sqlmodel import Field, Relationship, SQLModel

# Import for type checking
if TYPE_CHECKING:
    from app.models.models import User, UserPublic


# Shared properties
class CvBase(SQLModel):
    name: str = Field(max_length=255)
    description: str | None = Field(default=None, max_length=255)
    content: str | None = Field(default=None, sa_type=Text)


# Properties to receive via API on creation
class CvCreate(CvBase):
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)


# Properties to receive via API on update, all are optional
class CvUpdate(CvBase):
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)


# Database model, database table inferred from class name
class Cv(CvBase, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(
        foreign_key="user.id", nullable=False, ondelete="CASCADE"
    )
    created_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    updated_at: datetime.datetime = Field(default_factory=datetime.datetime.now)
    user: Optional["User"] = Relationship(back_populates="cvs")


# Properties to return via API, id is always required
class CvPublic(CvBase):
    id: uuid.UUID
    user_id: uuid.UUID


# Properties to return via API with user details
class CvPublicWithUser(CvBase):
    id: uuid.UUID
    user_id: uuid.UUID
    user: "UserPublic"


class CvsPublic(SQLModel):
    data: list[CvPublic]
    count: int


class CvsPublicWithUser(SQLModel):
    data: list[CvPublicWithUser]
    count: int


# Update forward references after all classes are defined
if not TYPE_CHECKING:
    from app.models.models import UserPublic

    CvPublicWithUser.model_rebuild()
