import os
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.main import app
from app.database import Base, get_db

# Read TEST_DATABASE_URL from environment or fallback to pg8000 default
TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+pg8000://postgres:12345@localhost:5432/student_course_test_db"
)

# Create Engine
engine = create_engine(TEST_DATABASE_URL)

# Create Session
TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

@pytest.fixture(scope="session", autouse=True)
def setup_database():
    # Setup tables once per session
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db():
    # Create a database session for a single test
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

@pytest.fixture(scope="function", autouse=True)
def clean_db(db):
    yield
    # Clean all tables and reset identity sequences after each test
    db.execute(text("TRUNCATE TABLE user_courses, users, courses RESTART IDENTITY CASCADE;"))
    db.commit()

@pytest.fixture(scope="function")
def client(db):
    # Override get_db to return the same test session
    def override_get_db():
        try:
            yield db
        finally:
            pass
            
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()