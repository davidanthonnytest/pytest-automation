import pytest
import requests
import time

BASE_URL = "https://reqres.in/api"
API_KEY = "reqres-free-v1"
HEADERS = {"Content-Type": "application/json", "x-api-key": API_KEY}

@pytest.fixture(scope="session")
def auth_token():
    """Login and return token for authorization"""
    payload = {"email": "eve.holt@reqres.in", "password": "cityslicka"}
    start = time.time()
    response = requests.post(f"{BASE_URL}/login", headers=HEADERS, json=payload)
    elapsed = time.time() - start

    assert response.status_code == 200
    assert "token" in response.json()
    assert elapsed < 2  # response time < 2s
    return response.json()["token"]

def invalid_token():
    """Invalid token"""
    return "invalid_token"

def test_login_negative():
    """Invalid login"""
    payload = {"email": "eve.holt@reqres.in"}
    response = requests.post(f"{BASE_URL}/login", headers=HEADERS, json=payload)
    assert response.status_code == 400
    assert "error" in response.json()

def test_login_invalid_email():
    """Invalid email"""
    payload = {"email": "eve.holt@reqr.in", "password": "cityslicka"}
    response = requests.post(f"{BASE_URL}/login", headers=HEADERS, json=payload)
    assert response.status_code == 400
    assert "error" in response.json()

def test_login_invalid_password():
    """Invalid password"""
    payload = {"email": "eve.holt@reqres.in", "password": ""}
    response = requests.post(f"{BASE_URL}/login", headers=HEADERS, json=payload)
    assert response.status_code == 400
    assert "error" in response.json()

def test_create_user(auth_token):
    headers = HEADERS | {"Authorization": f"Bearer {auth_token}"}
    payload = {"name": "John Doe", "job": "Developer"}
    response = requests.post(f"{BASE_URL}/users", headers=headers, json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert "id" in data
    assert response.headers["Content-Type"].startswith("application/json")

# def test_create_user_invalid_token(invalid_token):
#     headers = HEADERS | {"Authorization": f"Bearer {invalid_token}"}
#     payload = {"name": "John Doe", "job": "Developer"}
#     response = requests.post(f"{BASE_URL}/users", headers=headers, json=payload)
#     assert response.status_code == 401
#     assert "error" in response.json()
# invalid token ga berungsi di api ini
def test_get_users():
    response = requests.get(f"{BASE_URL}/users?page=2", headers=HEADERS)
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert isinstance(data["data"], list)
    assert len(data["data"]) > 0

def test_update_user():
    payload = {"name": "John Updated", "job": "Senior Developer"}
    response = requests.put(f"{BASE_URL}/users/2", headers=HEADERS, json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["job"] == "Senior Developer"

def test_delete_user():
    response = requests.delete(f"{BASE_URL}/users/2", headers=HEADERS)
    assert response.status_code == 204
    assert response.text == ""
