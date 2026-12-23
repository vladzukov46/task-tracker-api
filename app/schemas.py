"""Схемы входных и выходных данных REST API."""
from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints, field_validator

TaskStatus = Literal["new", "in_progress", "done"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Description = Annotated[str, StringConstraints(max_length=10000)]


class InputModel(BaseModel):
    # Не принимаем, например, присланный клиентом owner_id.
    model_config = ConfigDict(extra="forbid")


class RegisterRequest(InputModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(InputModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class TaskCreate(InputModel):
    title: Title
    description: Description | None = None
    status: TaskStatus = "new"


class TaskUpdate(InputModel):
    title: Title | None = None
    description: Description | None = None
    status: TaskStatus | None = None

    @field_validator("title", "status")
    @classmethod
    def reject_null(cls, value):
        # Пропущенное поле не изменяется, но явный null недопустим.
        if value is None:
            raise ValueError("Поле не может быть null")
        return value


class TaskResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: TaskStatus
    owner_id: int
    created_at: datetime
    updated_at: datetime
