from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.schemas.user_course import AssignCourses
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    return user_service.create_user(db=db, user_in=user)

@router.get("", response_model=List[UserResponse])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return user_service.get_users(db=db, skip=skip, limit=limit)

@router.get("/{id}", response_model=UserResponse)
def read_user(id: int, db: Session = Depends(get_db)):
    return user_service.get_user_by_id(db=db, user_id=id)

@router.put("/{id}", response_model=UserResponse)
def update_user(id: int, user: UserUpdate, db: Session = Depends(get_db)):
    return user_service.update_user(db=db, user_id=id, user_in=user)

@router.delete("/{id}")
def delete_user(id: int, db: Session = Depends(get_db)):
    user_service.soft_delete_user(db=db, user_id=id)
    return {"message": "User deleted successfully"}

@router.put("/{id}/courses", response_model=UserResponse)
def assign_courses(id: int, courses: AssignCourses, db: Session = Depends(get_db)):
    return user_service.assign_courses_to_user(
        db=db,
        user_id=id,
        course_ids=courses.course_ids
    )
