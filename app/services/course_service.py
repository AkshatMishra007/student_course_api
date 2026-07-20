from app import database
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.course import Course
from app.schemas.course import CourseCreate, CourseUpdate
from typing import List

def get_course_by_id(db: Session, course_id: int) -> Course:
    course = db.query(Course).filter(Course.id == course_id, Course.is_deleted == False).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    return course

def get_courses(db: Session, skip: int = 0, limit: int = 100) -> List[Course]:
    limit = min(limit, 100)
    return db.query(Course).filter(Course.is_deleted == False).offset(skip).limit(limit).all()

def create_course(db: Session, course_in: CourseCreate) -> Course:
    # Check duplicate course name globally to avoid unique constraint failures
    existing = db.query(Course).filter(Course.course_name == course_in.course_name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Duplicate course"
        )
    db_course = Course(
        course_name=course_in.course_name,
        description=course_in.description,
        price=course_in.price,
        duration=course_in.duration
    )
    db.add(db_course)
    db.commit()
    db.refresh(db_course)
    return db_course

def update_course(db: Session, course_id: int, course_in: CourseUpdate) -> Course:
    db_course = get_course_by_id(db, course_id)
    
    update_data = course_in.model_dump(exclude_unset=True)
    if "course_name" in update_data:
        name_val = update_data["course_name"]
        existing = db.query(Course).filter(Course.course_name == name_val, Course.id != course_id).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Duplicate course"
            )
            
    for key, value in update_data.items():
        setattr(db_course, key, value)
        
    db.commit()
    return get_course_by_id(db, course_id)

def soft_delete_course(db: Session, course_id: int) -> Course:
    db_course = get_course_by_id(db, course_id)
    db_course.is_deleted = True
    db.commit()
    db.refresh(db_course)
    return db_course
