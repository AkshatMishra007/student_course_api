from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, field_validator
import re

class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., min_length=5, max_length=100)

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_regex, v):
            raise ValueError("Invalid email format")
        return v.lower()

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[str] = Field(None, min_length=5, max_length=100)
    is_deleted: Optional[bool] = None

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        email_regex = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_regex, v):
            raise ValueError("Invalid email format")
        return v.lower()

class SimpleCourse(BaseModel):
    id: int
    course_name: str

    model_config = {
        "from_attributes": True
    }

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    courses: List[SimpleCourse] = []

    model_config = {
        "from_attributes": True
    }
