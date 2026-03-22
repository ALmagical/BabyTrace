"""
Test Pregnancy API Endpoints
"""
import pytest
from fastapi.testclient import TestClient
from datetime import date, timedelta
from app.main import app
from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.models.user import User
from app.models.pregnancy import Pregnancy
from app.services.auth import create_access_token
import uuid

# Create test database
Base.metadata.create_all(bind=engine)

client = TestClient(app)


def get_test_token(user_id: str):
    """Generate test JWT token"""
    return create_access_token(data={"user_id": str(user_id)})


@pytest.fixture
def test_user():
    """Create a test user"""
    db = SessionLocal()
    user = User(
        id=uuid.uuid4(),
        email=f"test_{uuid.uuid4()}@example.com",
        password_hash="hashed_password",
        nickname="Test User"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    yield user
    # Cleanup
    db.query(Pregnancy).filter(Pregnancy.user_id == user.id).delete()
    db.delete(user)
    db.commit()
    db.close()


def test_create_pregnancy(test_user):
    """Test creating a pregnancy record"""
    token = get_test_token(test_user.id)
    headers = {"Authorization": f"Bearer {token}"}
    
    last_period = date.today() - timedelta(days=30)
    
    response = client.post(
        "/api/v1/pregnancies/",
        headers=headers,
        json={
            "last_period_date": last_period.isoformat(),
            "baby_name": "小宝贝"
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["baby_name"] == "小宝贝"
    assert data["current_week"] >= 1
    assert data["due_date"] is not None
    assert data["pregnancy_stage"] in ["early", "middle", "late"]
    
    # Verify due date calculation (280 days from last period)
    due_date = date.fromisoformat(data["due_date"])
    expected_due = last_period + timedelta(days=280)
    assert due_date == expected_due


def test_list_pregnancies(test_user):
    """Test listing pregnancies"""
    token = get_test_token(test_user.id)
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create first pregnancy
    last_period = date.today() - timedelta(days=30)
    client.post(
        "/api/v1/pregnancies/",
        headers=headers,
        json={
            "last_period_date": last_period.isoformat(),
            "baby_name": "宝宝 1"
        }
    )
    
    # Create second pregnancy
    last_period2 = date.today() - timedelta(days=60)
    client.post(
        "/api/v1/pregnancies/",
        headers=headers,
        json={
            "last_period_date": last_period2.isoformat(),
            "baby_name": "宝宝 2"
        }
    )
    
    # List all
    response = client.get("/api/v1/pregnancies/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["baby_name"] == "宝宝 2"  # Most recent first


def test_get_pregnancy(test_user):
    """Test getting a single pregnancy"""
    token = get_test_token(test_user.id)
    headers = {"Authorization": f"Bearer {token}"}
    
    last_period = date.today() - timedelta(days=30)
    create_response = client.post(
        "/api/v1/pregnancies/",
        headers=headers,
        json={
            "last_period_date": last_period.isoformat(),
            "baby_name": "测试宝宝"
        }
    )
    pregnancy_id = create_response.json()["id"]
    
    # Get pregnancy
    response = client.get(f"/api/v1/pregnancies/{pregnancy_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["baby_name"] == "测试宝宝"
    assert data["id"] == pregnancy_id


def test_update_pregnancy(test_user):
    """Test updating a pregnancy"""
    token = get_test_token(test_user.id)
    headers = {"Authorization": f"Bearer {token}"}
    
    last_period = date.today() - timedelta(days=30)
    create_response = client.post(
        "/api/v1/pregnancies/",
        headers=headers,
        json={
            "last_period_date": last_period.isoformat(),
            "baby_name": "原名"
        }
    )
    pregnancy_id = create_response.json()["id"]
    
    # Update
    response = client.put(
        f"/api/v1/pregnancies/{pregnancy_id}",
        headers=headers,
        json={
            "baby_name": "新名字",
            "status": "active"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["baby_name"] == "新名字"


def test_delete_pregnancy(test_user):
    """Test deleting a pregnancy"""
    token = get_test_token(test_user.id)
    headers = {"Authorization": f"Bearer {token}"}
    
    last_period = date.today() - timedelta(days=30)
    create_response = client.post(
        "/api/v1/pregnancies/",
        headers=headers,
        json={
            "last_period_date": last_period.isoformat(),
            "baby_name": "要删除的宝宝"
        }
    )
    pregnancy_id = create_response.json()["id"]
    
    # Delete
    response = client.delete(f"/api/v1/pregnancies/{pregnancy_id}", headers=headers)
    assert response.status_code == 204
    
    # Verify deleted
    get_response = client.get(f"/api/v1/pregnancies/{pregnancy_id}", headers=headers)
    assert get_response.status_code == 404


def test_get_milestone(test_user):
    """Test getting pregnancy milestone"""
    token = get_test_token(test_user.id)
    headers = {"Authorization": f"Bearer {token}"}
    
    # Create pregnancy at week 1
    last_period = date.today()
    create_response = client.post(
        "/api/v1/pregnancies/",
        headers=headers,
        json={
            "last_period_date": last_period.isoformat(),
            "baby_name": "里程碑测试"
        }
    )
    pregnancy_id = create_response.json()["id"]
    
    # Get milestone
    response = client.get(
        f"/api/v1/pregnancies/{pregnancy_id}/milestone",
        headers=headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["week"] == 1
    assert data["title"] is not None
    assert data["description"] is not None


def test_get_milestone_by_week():
    """Test getting milestone by specific week"""
    response = client.get("/api/v1/pregnancies/milestones/20")
    assert response.status_code == 200
    data = response.json()
    assert data["week"] == 20
    assert "玉米" in data["baby_size_comparison"]  # Week 20 is corn size


def test_get_stage_info():
    """Test getting pregnancy stage information"""
    response = client.get("/api/v1/pregnancies/stages/early")
    assert response.status_code == 200
    data = response.json()
    assert data["stage"] == "early"
    assert data["stage_name"] == "孕早期"
    assert data["week_range"] == "1-12 周"


def test_pregnancy_calculation():
    """Test pregnancy week calculation"""
    token = get_test_token(uuid.uuid4())
    headers = {"Authorization": f"Bearer {token}"}
    
    # Test different scenarios
    test_cases = [
        (0, 1),      # Today = week 1
        (7, 2),      # 7 days = week 2
        (14, 3),     # 14 days = week 3
        (84, 13),    # 84 days = week 13 (end of first trimester)
        (180, 27),   # 180 days = week 27
        (270, 40),   # 270 days = week 40 (capped)
    ]
    
    for days_elapsed, expected_week in test_cases:
        last_period = date.today() - timedelta(days=days_elapsed)
        response = client.post(
            "/api/v1/pregnancies/",
            headers=headers,
            json={
                "last_period_date": last_period.isoformat(),
            }
        )
        data = response.json()
        assert data["current_week"] == expected_week, f"Failed for {days_elapsed} days"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
