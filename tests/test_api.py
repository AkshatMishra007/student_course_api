import pytest
from fastapi.testclient import TestClient

# =====================================================================
# USER ENDPOINT TESTS
# =====================================================================

def test_create_user_success(client: TestClient):
    response = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["name"] == "Alice"
    assert data["email"] == "alice@example.com"
    assert data["is_deleted"] is False
    assert "courses" in data

def test_create_user_duplicate_email(client: TestClient):
    # Create first user
    response1 = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    assert response1.status_code == 201
    
    # Create second user with duplicate email
    response2 = client.post("/users", json={"name": "Bob", "email": "alice@example.com"})
    assert response2.status_code == 409
    assert response2.json()["detail"] == "Duplicate email"

def test_create_user_validation_errors(client: TestClient):
    # Missing name
    response = client.post("/users", json={"email": "abc@gmail.com"})
    assert response.status_code == 422

    # Missing email
    response = client.post("/users", json={"name": "Rahul"})
    assert response.status_code == 422

    # Invalid email format
    response = client.post("/users", json={"name": "Rahul", "email": "rahulgmail.com"})
    assert response.status_code == 422

    # Name too short
    response = client.post("/users", json={"name": "A", "email": "a@gmail.com"})
    assert response.status_code == 422

    # Empty payload
    response = client.post("/users", json={})
    assert response.status_code == 422

def test_get_all_users(client: TestClient):
    # Initially empty
    response = client.get("/users")
    assert response.status_code == 200
    assert response.json() == []

    # Insert a user
    client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    
    response = client.get("/users")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Alice"

def test_get_user_by_id_success(client: TestClient):
    # Insert user
    res = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    user_id = res.json()["id"]

    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Alice"

def test_get_user_by_id_invalid(client: TestClient):
    # Non-existent integer ID (404)
    response = client.get("/users/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

    # Invalid ID format (non-integer, 422)
    response = client.get("/users/abc")
    assert response.status_code == 422

def test_update_user_success(client: TestClient):
    # Insert user
    res = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    user_id = res.json()["id"]

    # Update name and email
    response = client.put(f"/users/{user_id}", json={"name": "Alicia", "email": "alicia@example.com"})
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Alicia"
    assert data["email"] == "alicia@example.com"

def test_update_user_duplicate_email(client: TestClient):
    # Create two users
    client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    res2 = client.post("/users", json={"name": "Bob", "email": "bob@example.com"})
    bob_id = res2.json()["id"]

    # Attempt to update Bob's email to Alice's
    response = client.put(f"/users/{bob_id}", json={"email": "alice@example.com"})
    assert response.status_code == 409
    assert response.json()["detail"] == "Duplicate email"

def test_delete_user_soft(client: TestClient):
    # Create user
    res = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    user_id = res.json()["id"]

    # Delete
    response = client.delete(f"/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["message"] == "User deleted successfully"

    # Get by ID should now fail with 404 since it's soft-deleted
    get_res = client.get(f"/users/{user_id}")
    assert get_res.status_code == 404

def test_get_users_excludes_soft_deleted(client: TestClient):
    # Create two users
    res1 = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    client.post("/users", json={"name": "Bob", "email": "bob@example.com"})
    alice_id = res1.json()["id"]

    # Delete Alice
    client.delete(f"/users/{alice_id}")

    # List users -> should only contain Bob
    response = client.get("/users")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Bob"


# =====================================================================
# COURSE ENDPOINT TESTS
# =====================================================================

def test_create_course_success(client: TestClient):
    response = client.post("/courses", json={
        "course_name": "FastAPI",
        "description": "FastAPI Backend",
        "price": 1999.50,
        "duration": 15
    })
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["course_name"] == "FastAPI"
    assert data["price"] == "1999.50"
    assert data["duration"] == 15
    assert data["is_deleted"] is False

def test_create_course_duplicate_name(client: TestClient):
    client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    response = client.post("/courses", json={"course_name": "FastAPI", "price": 200, "duration": 20})
    assert response.status_code == 409
    assert response.json()["detail"] == "Duplicate course"

def test_create_course_validation_errors(client: TestClient):
    # Missing name
    response = client.post("/courses", json={"price": 100, "duration": 10})
    assert response.status_code == 422

    # Missing price
    response = client.post("/courses", json={"course_name": "FastAPI", "duration": 10})
    assert response.status_code == 422

    # Missing duration
    response = client.post("/courses", json={"course_name": "FastAPI", "price": 100})
    assert response.status_code == 422

    # Negative price
    response = client.post("/courses", json={"course_name": "FastAPI", "price": -5, "duration": 10})
    assert response.status_code == 422

    # Negative duration
    response = client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": -2})
    assert response.status_code == 422

def test_get_all_courses(client: TestClient):
    response = client.get("/courses")
    assert response.status_code == 200
    assert response.json() == []

    client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    
    response = client.get("/courses")
    assert response.status_code == 200
    assert len(response.json()) == 1

def test_get_course_by_id_success(client: TestClient):
    res = client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    course_id = res.json()["id"]

    response = client.get(f"/courses/{course_id}")
    assert response.status_code == 200
    assert response.json()["course_name"] == "FastAPI"

def test_get_course_by_id_invalid(client: TestClient):
    # Non-existent ID
    response = client.get("/courses/999")
    assert response.status_code == 404

    # Invalid ID format
    response = client.get("/courses/abc")
    assert response.status_code == 422

def test_update_course_success(client: TestClient):
    res = client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    course_id = res.json()["id"]

    response = client.put(f"/courses/{course_id}", json={
        "course_name": "FastAPI Advanced",
        "price": 2500,
        "duration": 20
    })
    assert response.status_code == 200
    data = response.json()
    assert data["course_name"] == "FastAPI Advanced"
    assert data["price"] == "2500.00"
    assert data["duration"] == 20

def test_update_course_duplicate_name(client: TestClient):
    client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    res2 = client.post("/courses", json={"course_name": "Python", "price": 100, "duration": 10})
    python_id = res2.json()["id"]

    response = client.put(f"/courses/{python_id}", json={"course_name": "FastAPI"})
    assert response.status_code == 409
    assert response.json()["detail"] == "Duplicate course"

def test_delete_course_soft(client: TestClient):
    res = client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    course_id = res.json()["id"]

    response = client.delete(f"/courses/{course_id}")
    assert response.status_code == 200
    assert response.json()["message"] == "Course deleted successfully"

    # Get by ID should fail
    get_res = client.get(f"/courses/{course_id}")
    assert get_res.status_code == 404

def test_get_courses_excludes_soft_deleted(client: TestClient):
    res1 = client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    client.post("/courses", json={"course_name": "Python", "price": 100, "duration": 10})
    fastapi_id = res1.json()["id"]

    client.delete(f"/courses/{fastapi_id}")

    response = client.get("/courses")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["course_name"] == "Python"


# =====================================================================
# COURSE ASSIGNMENT TESTS
# =====================================================================

def test_assign_courses_success(client: TestClient):
    # Setup user and two courses
    res_user = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    user_id = res_user.json()["id"]

    res_c1 = client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    res_c2 = client.post("/courses", json={"course_name": "Python", "price": 100, "duration": 10})
    c1_id = res_c1.json()["id"]
    c2_id = res_c2.json()["id"]

    # Assign courses
    response = client.put(f"/users/{user_id}/courses", json={"course_ids": [c1_id, c2_id]})
    assert response.status_code == 200
    data = response.json()
    assert len(data["courses"]) == 2
    assigned_ids = [c["id"] for c in data["courses"]]
    assert c1_id in assigned_ids
    assert c2_id in assigned_ids

def test_replace_assignments(client: TestClient):
    # Setup user and three courses
    res_user = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    user_id = res_user.json()["id"]

    res_c1 = client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    res_c2 = client.post("/courses", json={"course_name": "Python", "price": 100, "duration": 10})
    res_c3 = client.post("/courses", json={"course_name": "React", "price": 100, "duration": 10})
    c1_id = res_c1.json()["id"]
    c2_id = res_c2.json()["id"]
    c3_id = res_c3.json()["id"]

    # First assignment: FastAPI and Python
    client.put(f"/users/{user_id}/courses", json={"course_ids": [c1_id, c2_id]})

    # Second assignment: Python and React (FastAPI should be unassigned)
    response = client.put(f"/users/{user_id}/courses", json={"course_ids": [c2_id, c3_id]})
    assert response.status_code == 200
    data = response.json()
    assert len(data["courses"]) == 2
    assigned_ids = [c["id"] for c in data["courses"]]
    assert c1_id not in assigned_ids
    assert c2_id in assigned_ids
    assert c3_id in assigned_ids

def test_assign_courses_invalid_user(client: TestClient):
    res_c = client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    c_id = res_c.json()["id"]

    # Non-existent user
    response = client.put("/users/999/courses", json={"course_ids": [c_id]})
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

def test_assign_courses_invalid_course(client: TestClient):
    res_user = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    user_id = res_user.json()["id"]

    # Non-existent course id
    response = client.put(f"/users/{user_id}/courses", json={"course_ids": [999]})
    assert response.status_code == 404
    assert response.json()["detail"] == "One or more course IDs are invalid or deleted"

def test_assign_courses_empty_list(client: TestClient):
    # Setup user and course
    res_user = client.post("/users", json={"name": "Alice", "email": "alice@example.com"})
    user_id = res_user.json()["id"]
    res_c = client.post("/courses", json={"course_name": "FastAPI", "price": 100, "duration": 10})
    c_id = res_c.json()["id"]

    # Assign
    client.put(f"/users/{user_id}/courses", json={"course_ids": [c_id]})

    # Assign empty list to clear
    response = client.put(f"/users/{user_id}/courses", json={"course_ids": []})
    assert response.status_code == 200
    assert len(response.json()["courses"]) == 0