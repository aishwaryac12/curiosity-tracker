from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class UserBase(BaseModel):
    email: EmailStr = Field(max_length=255)


class UserCreate(UserBase):
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def password_fits_bcrypt(cls, password: str) -> str:
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Password must be at most 72 UTF-8 bytes for bcrypt")
        return password


class UserResponse(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class SavedItemBase(BaseModel):
    title: str = Field(max_length=255)
    description: str | None = None
    url: str = Field(max_length=255)


class SavedItemCreate(SavedItemBase):
    user_id: int


class SavedItemResponse(SavedItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    user_id: int

class ClassificationBase(BaseModel):
    topic: str
    subtopic:str
    depth: str

class ClassificationResponse(ClassificationBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    saved_item_id: int
    created_at: datetime


class ClassificationCreate(ClassificationBase):
    saved_item_id:int


# class TopicSummaryResponse(BaseModel):