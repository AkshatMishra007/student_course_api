from datetime import datetime
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, Field

class CourseCreate(BaseModel):
    course_name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    price: Decimal = Field(..., ge=0.0)
    duration: int = Field(..., gt=0)

class CourseUpdate(BaseModel):
    course_name: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    price: Optional[Decimal] = Field(None, ge=0.0)
    duration: Optional[int] = Field(None, gt=0)
    is_deleted: Optional[bool] = None

class SimpleUser(BaseModel):
    id: int
    name: str

    model_config = {
        "from_attributes": True
    }

class CourseResponse(BaseModel):
    id: int
    course_name: str
    description: Optional[str]
    price: Decimal
    duration: int
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    users: List[SimpleUser] = []

    model_config = {
        "from_attributes": True
    }
