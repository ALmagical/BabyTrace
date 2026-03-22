"""
Test Reminders API
"""
import pytest
import asyncio
from datetime import datetime, timedelta
from uuid import uuid4
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_reminder(client: AsyncClient, auth_headers: dict):
    """Test creating a reminder"""
    reminder_data = {
        "reminder_type": "checkup",
        "title": "Test Checkup Reminder",
        "description": "This is a test reminder",
        "scheduled_at": (datetime.now() + timedelta(days=1)).isoformat(),
        "repeat_rule": "none"
    }
    
    response = await client.post(
        "/api/v1/reminders",
        json=reminder_data,
        headers=auth_headers
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == reminder_data["title"]
    assert data["reminder_type"] == "checkup"
    assert data["status"] == "pending"
    assert "id" in data


@pytest.mark.asyncio
async def test_get_reminders(client: AsyncClient, auth_headers: dict):
    """Test getting list of reminders"""
    response = await client.get(
        "/api/v1/reminders",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "reminders" in data
    assert "total" in data
    assert "pending_count" in data


@pytest.mark.asyncio
async def test_get_reminder_by_id(client: AsyncClient, auth_headers: dict, created_reminder_id: str):
    """Test getting a specific reminder"""
    response = await client.get(
        f"/api/v1/reminders/{created_reminder_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == created_reminder_id


@pytest.mark.asyncio
async def test_update_reminder(client: AsyncClient, auth_headers: dict, created_reminder_id: str):
    """Test updating a reminder"""
    update_data = {
        "title": "Updated Reminder Title",
        "description": "Updated description"
    }
    
    response = await client.put(
        f"/api/v1/reminders/{created_reminder_id}",
        json=update_data,
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == update_data["title"]


@pytest.mark.asyncio
async def test_mark_reminder_as_read(client: AsyncClient, auth_headers: dict, created_reminder_id: str):
    """Test marking a reminder as read"""
    response = await client.post(
        f"/api/v1/reminders/{created_reminder_id}/mark-read",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "read"
    assert data["read_at"] is not None


@pytest.mark.asyncio
async def test_mark_reminder_as_completed(client: AsyncClient, auth_headers: dict):
    """Test marking a reminder as completed"""
    # Create a reminder first
    reminder_data = {
        "reminder_type": "medication",
        "title": "Medication Reminder",
        "scheduled_at": (datetime.now() + timedelta(hours=1)).isoformat(),
    }
    
    create_response = await client.post(
        "/api/v1/reminders",
        json=reminder_data,
        headers=auth_headers
    )
    reminder_id = create_response.json()["id"]
    
    # Mark as completed
    response = await client.post(
        f"/api/v1/reminders/{reminder_id}/complete",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "completed"
    assert data["completed_at"] is not None


@pytest.mark.asyncio
async def test_mark_reminder_as_skipped(client: AsyncClient, auth_headers: dict):
    """Test marking a reminder as skipped"""
    # Create a reminder first
    reminder_data = {
        "reminder_type": "other",
        "title": "Skip Test Reminder",
        "scheduled_at": (datetime.now() + timedelta(hours=2)).isoformat(),
    }
    
    create_response = await client.post(
        "/api/v1/reminders",
        json=reminder_data,
        headers=auth_headers
    )
    reminder_id = create_response.json()["id"]
    
    # Skip the reminder
    response = await client.post(
        f"/api/v1/reminders/{reminder_id}/skip?reason=Not%20needed",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "skipped"
    assert data["skip_reason"] == "Not needed"


@pytest.mark.asyncio
async def test_delete_reminder(client: AsyncClient, auth_headers: dict, created_reminder_id: str):
    """Test deleting a reminder"""
    response = await client.delete(
        f"/api/v1/reminders/{created_reminder_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 204
    
    # Verify it's deleted
    get_response = await client.get(
        f"/api/v1/reminders/{created_reminder_id}",
        headers=auth_headers
    )
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_filter_reminders_by_status(client: AsyncClient, auth_headers: dict):
    """Test filtering reminders by status"""
    # Create reminders with different statuses
    for i in range(3):
        await client.post(
            "/api/v1/reminders",
            json={
                "reminder_type": "other",
                "title": f"Test Reminder {i}",
                "scheduled_at": (datetime.now() + timedelta(days=i+1)).isoformat(),
            },
            headers=auth_headers
        )
    
    # Filter by pending
    response = await client.get(
        "/api/v1/reminders?status=pending",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert all(r["status"] == "pending" for r in data["reminders"])


@pytest.mark.asyncio
async def test_filter_reminders_by_type(client: AsyncClient, auth_headers: dict):
    """Test filtering reminders by type"""
    # Filter by checkup type
    response = await client.get(
        "/api/v1/reminders?reminder_type=checkup",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert all(r["reminder_type"] == "checkup" for r in data["reminders"])


@pytest.mark.asyncio
async def test_auto_generate_reminders(
    client: AsyncClient,
    auth_headers: dict,
    created_pregnancy_id: str
):
    """Test auto-generating reminders for a pregnancy"""
    request_data = {
        "pregnancy_id": created_pregnancy_id,
        "generate_checkup": True,
        "generate_medication": True,
        "generate_kick_count": True
    }
    
    response = await client.post(
        "/api/v1/reminders/auto-generate",
        json=request_data,
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Should generate multiple reminders
    assert len(data) > 0


@pytest.mark.asyncio
async def test_generate_checkup_plan(
    client: AsyncClient,
    auth_headers: dict,
    created_pregnancy_id: str
):
    """Test generating a prenatal checkup plan"""
    request_data = {
        "pregnancy_id": created_pregnancy_id,
        "due_date": (datetime.now() + timedelta(days=200)).strftime("%Y-%m-%d")
    }
    
    response = await client.post(
        "/api/v1/reminders/checkup-plans/generate",
        json=request_data,
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Should generate 12 standard checkups
    assert len(data) >= 10


@pytest.mark.asyncio
async def test_get_checkup_plans(
    client: AsyncClient,
    auth_headers: dict,
    created_pregnancy_id: str
):
    """Test getting checkup plans for a pregnancy"""
    # First generate a plan
    await client.post(
        "/api/v1/reminders/checkup-plans/generate",
        json={
            "pregnancy_id": created_pregnancy_id,
            "due_date": (datetime.now() + timedelta(days=200)).strftime("%Y-%m-%d")
        },
        headers=auth_headers
    )
    
    # Get the plans
    response = await client.get(
        f"/api/v1/reminders/checkup-plans?pregnancy_id={created_pregnancy_id}",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "plans" in data
    assert "total" in data
    assert "completed_count" in data
    assert "upcoming_count" in data


@pytest.mark.asyncio
async def test_update_checkup_plan(
    client: AsyncClient,
    auth_headers: dict,
    created_pregnancy_id: str
):
    """Test updating a checkup plan"""
    # Generate a plan first
    generate_response = await client.post(
        "/api/v1/reminders/checkup-plans/generate",
        json={
            "pregnancy_id": created_pregnancy_id,
            "due_date": (datetime.now() + timedelta(days=200)).strftime("%Y-%m-%d")
        },
        headers=auth_headers
    )
    plan_id = generate_response.json()[0]["id"]
    
    # Update the plan
    update_data = {
        "status": "scheduled",
        "hospital": "Test Hospital",
        "notes": "Test notes"
    }
    
    response = await client.put(
        f"/api/v1/reminders/checkup-plans/{plan_id}",
        json=update_data,
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "scheduled"
    assert data["hospital"] == "Test Hospital"
    assert data["notes"] == "Test notes"


@pytest.mark.asyncio
async def test_get_checkup_templates(client: AsyncClient, auth_headers: dict):
    """Test getting checkup plan templates"""
    response = await client.get(
        "/api/v1/reminders/templates/checkup",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Should have 12 standard templates
    assert len(data) >= 10


@pytest.mark.asyncio
async def test_get_medication_templates(client: AsyncClient, auth_headers: dict):
    """Test getting medication templates"""
    response = await client.get(
        "/api/v1/reminders/templates/medication",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Should have at least 7 common medications
    assert len(data) >= 5


@pytest.mark.asyncio
async def test_get_medication_templates_by_week(client: AsyncClient, auth_headers: dict):
    """Test getting medication templates filtered by gestational week"""
    response = await client.get(
        "/api/v1/reminders/templates/medication?gestational_week=20",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    # Should return medications applicable at week 20
    for med in data:
        week_start = med.get("gestational_week_start")
        week_end = med.get("gestational_week_end")
        if week_start is not None:
            assert week_start <= 20
        if week_end is not None:
            assert week_end >= 20


# Fixtures

@pytest.fixture
async def client():
    """Create test client"""
    from app.main import app
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def auth_headers(client: AsyncClient):
    """Create test user and get auth token"""
    # Create a test user
    user_data = {
        "email": f"test_{uuid4()}@example.com",
        "password": "testpassword123",
        "name": "Test User"
    }
    
    response = await client.post("/api/v1/users/register", json=user_data)
    assert response.status_code == 200
    
    # Login
    login_data = {
        "username": user_data["email"],
        "password": user_data["password"]
    }
    
    response = await client.post("/api/v1/users/login", data=login_data)
    assert response.status_code == 200
    
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def created_pregnancy_id(client: AsyncClient, auth_headers: dict):
    """Create a test pregnancy"""
    pregnancy_data = {
        "due_date": (datetime.now() + timedelta(days=200)).strftime("%Y-%m-%d"),
        "last_period_date": (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d"),
        "baby_name": "Test Baby"
    }
    
    response = await client.post(
        "/api/v1/pregnancies",
        json=pregnancy_data,
        headers=auth_headers
    )
    assert response.status_code == 201
    return response.json()["id"]


@pytest.fixture
async def created_reminder_id(client: AsyncClient, auth_headers: dict):
    """Create a test reminder"""
    reminder_data = {
        "reminder_type": "other",
        "title": "Test Reminder",
        "description": "This is a test reminder",
        "scheduled_at": (datetime.now() + timedelta(days=1)).isoformat(),
    }
    
    response = await client.post(
        "/api/v1/reminders",
        json=reminder_data,
        headers=auth_headers
    )
    assert response.status_code == 201
    return response.json()["id"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
