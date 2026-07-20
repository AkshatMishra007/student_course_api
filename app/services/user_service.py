from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from typing import List

def get_user_by_id(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id, User.is_deleted == False).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    limit = min(limit, 100)
    return db.query(User).filter(User.is_deleted == False).offset(skip).limit(limit).all()

def create_user(db: Session, user_in: UserCreate) -> User:
    # Check duplicate email globally (including soft-deleted to avoid DB unique constraint failures)
    existing = db.query(User).filter(User.email == user_in.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Duplicate email"
        )
    db_user = User(
        name=user_in.name,
        email=user_in.email.lower()
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_in: UserUpdate) -> User:
    db_user = get_user_by_id(db, user_id)
    
    update_data = user_in.model_dump(exclude_unset=True)
    
    if "email" in update_data:
        email_val = update_data["email"].lower()
        existing = db.query(User).filter(User.email == email_val, User.id != user_id).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Duplicate email"
            )
        update_data["email"] = email_val
        
    for key, value in update_data.items():
        setattr(db_user, key, value)
        
    db.commit()
    return (
    db.query(User)
      .filter(User.id == user_id)
      .first()
)

def soft_delete_user(db: Session, user_id: int) -> User:
    db_user = get_user_by_id(db, user_id)
    db_user.is_deleted = True
    db.commit()
    db.refresh(db_user)
    return db_user

def assign_courses_to_user(db: Session, user_id: int, course_ids: List[int]) -> User:
    from app.models.course import Course
    from app.models.user_course import UserCourse

    db_user = get_user_by_id(db, user_id)

    unique_course_ids = set(course_ids)
    if unique_course_ids:
        active_courses = db.query(Course).filter(
            Course.id.in_(unique_course_ids),
            Course.is_deleted == False
        ).all()

        if len(active_courses) != len(unique_course_ids):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or more course IDs are invalid or deleted"
            )

    # 3. Delete existing mappings
    db.query(UserCourse).filter(UserCourse.user_id == user_id).delete()

    # 4. Insert new mappings
    for course_id in unique_course_ids:
        new_mapping = UserCourse(user_id=user_id, course_id=course_id)
        db.add(new_mapping)

    # 5. Return updated user
    db.commit()
    db.refresh(db_user)
    return db_user