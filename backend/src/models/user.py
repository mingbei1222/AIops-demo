from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8, max_length=100)
    role: Literal["employee", "agent", "admin"]


class UserLogin(BaseModel):
    username: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str
    is_active: bool
    department: str | None = None
    position: str | None = None
    frequent_topics: list[str] | None = None
    created_at: datetime | None = None


class LoginResponseData(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserPublic
