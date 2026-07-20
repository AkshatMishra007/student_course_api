from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.schemas.course import CourseCreate, CourseUpdate, CourseResponse
from app.services import course_service

router = APIRouter(prefix="/courses", tags=["Courses"])

@router.post("", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
def create_course(course: CourseCreate, db: Session = Depends(get_db)):
    return course_service.create_course(db=db, course_in=course)

@router.get("", response_model=List[CourseResponse])
def read_courses(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return course_service.get_courses(db=db, skip=skip, limit=limit)

@router.get("/{id}", response_model=CourseResponse)
def read_course(id: int, db: Session = Depends(get_db)):
    return course_service.get_course_by_id(db=db, course_id=id)

@router.put("/{id}", response_model=CourseResponse)
def update_course(id: int, course: CourseUpdate, db: Session = Depends(get_db)):
    return course_service.update_course(db=db, course_id=id, course_in=course)

@router.delete("/{id}")
def delete_course(id: int, db: Session = Depends(get_db)):
    course_service.soft_delete_course(db=db, course_id=id)
    return {"message": "Course deleted successfully"}

@router.post("/users/{id}/courses")
def create_course(id: int, course: CourseCreate, db: Session = Depends(get_db)):
    return course_service.create_course(db=db, course_in=course)