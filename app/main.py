from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.models.user import User
from app.models.course import Course
from app.models.user_course import UserCourse
from app.routers import user_router, course_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Student Course Management System API",
    description="Production-ready Student Course Management System REST API built with FastAPI, SQLAlchemy, and PostgreSQL.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router.router)
app.include_router(course_router.router)

@app.get("/", tags=["Root"])
def read_root():
    return {
        "message": "Student Course API Running"
    }
