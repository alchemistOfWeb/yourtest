from typing import Optional
import re
from pydantic import BaseModel, Field, EmailStr, field_validator


class UsersAddSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)

    @field_validator("username")
    def username_must_be_alphanumeric(cls, v):
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("Username must be alphanumeric")
        return v

class UserUpdateSchema(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    bio: Optional[str] = None

    @field_validator("username")
    def username_must_be_alphanumeric(cls, v):
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("Username must be alphanumeric")
        return v

class UserResponseSchema(BaseModel):
    id: int
    username: str
    email: EmailStr
    full_name: str
    bio: Optional[str]

    class Config:
        from_attributes = True
