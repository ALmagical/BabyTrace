"""
Authentication API Tests
Run with: pytest test_auth.py -v
"""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import engine, SessionLocal
from app.db.base import Base
from app.models.user import User
from app.services.auth import get_password_hash, VerificationCodeService

client = TestClient(app)


@pytest.fixture(scope="function")
def db():
    """Create fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def test_user(db):
    """Create a test user"""
    user = User(
        email="test@example.com",
        password_hash=get_password_hash("password123"),
        nickname="Test User",
        phone="13800138000",
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_register_success():
    """Test successful user registration"""
    response = client.post(
        "/api/v1/users/register",
        json={
            "email": "newuser@example.com",
            "password": "password123",
            "nickname": "New User",
            "phone": "13900139000",
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["nickname"] == "New User"
    assert "id" in data


def test_register_duplicate_email(db, test_user):
    """Test registration with duplicate email"""
    response = client.post(
        "/api/v1/users/register",
        json={
            "email": "test@example.com",
            "password": "password123",
            "nickname": "Duplicate",
        }
    )
    assert response.status_code == 400
    assert "已被注册" in response.json()["detail"]


def test_login_success(db, test_user):
    """Test successful login"""
    response = client.post(
        "/api/v1/users/login",
        json={
            "email": "test@example.com",
            "password": "password123",
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert "expires_in" in data


def test_login_wrong_password(db, test_user):
    """Test login with wrong password"""
    response = client.post(
        "/api/v1/users/login",
        json={
            "email": "test@example.com",
            "password": "wrongpassword",
        }
    )
    assert response.status_code == 401
    assert "邮箱或密码错误" in response.json()["detail"]


def test_login_nonexistent_user():
    """Test login with non-existent user"""
    response = client.post(
        "/api/v1/users/login",
        json={
            "email": "nonexistent@example.com",
            "password": "password123",
        }
    )
    assert response.status_code == 401


def test_send_verification_code():
    """Test sending verification code"""
    response = client.post(
        "/api/v1/users/verification-code",
        json={"phone": "13800138000"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "expires_in" in data


def test_phone_login_success():
    """Test successful phone login"""
    phone = "13700137000"
    
    # Send code
    code_response = client.post(
        "/api/v1/users/verification-code",
        json={"phone": phone}
    )
    assert code_response.status_code == 200
    
    # Get the code from console output (mock)
    code = VerificationCodeService._codes[phone]['code']
    
    # Login with code
    login_response = client.post(
        "/api/v1/users/login/phone",
        json={
            "phone": phone,
            "verification_code": code,
        }
    )
    assert login_response.status_code == 200
    assert "access_token" in login_response.json()


def test_phone_login_wrong_code():
    """Test phone login with wrong code"""
    phone = "13600136000"
    
    # Send code
    client.post(
        "/api/v1/users/verification-code",
        json={"phone": phone}
    )
    
    # Login with wrong code
    response = client.post(
        "/api/v1/users/login/phone",
        json={
            "phone": phone,
            "verification_code": "999999",
        }
    )
    assert response.status_code == 401


def test_get_current_user(db, test_user):
    """Test getting current user info"""
    # First login to get token
    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "test@example.com",
            "password": "password123",
        }
    )
    token = login_response.json()["access_token"]
    
    # Get current user
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["nickname"] == "Test User"


def test_invalid_token():
    """Test accessing protected route with invalid token"""
    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": "Bearer invalid_token"}
    )
    assert response.status_code == 401


def test_password_validation():
    """Test password validation"""
    # Too short password
    response = client.post(
        "/api/v1/users/register",
        json={
            "email": "test2@example.com",
            "password": "123",
        }
    )
    assert response.status_code == 422  # Validation error


def test_phone_validation():
    """Test phone number validation"""
    # Invalid phone
    response = client.post(
        "/api/v1/users/verification-code",
        json={"phone": "12345"}
    )
    assert response.status_code == 422
    
    # Valid phone
    response = client.post(
        "/api/v1/users/verification-code",
        json={"phone": "13800138000"}
    )
    assert response.status_code == 200


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
