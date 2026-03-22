"""
Reminders API
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import datetime, date
from uuid import UUID

from app.db.session import get_db
from app.services.reminder_service import (
    ReminderService, PrenatalCheckupService, AutoReminderGenerator
)
from app.schemas.reminder import (
    ReminderCreate, ReminderUpdate, ReminderResponse, ReminderListResponse,
    CheckupPlanCreate, CheckupPlanUpdate, CheckupPlanResponse, CheckupPlanListResponse,
    CheckupPlanTemplateResponse, MedicationTemplateResponse,
    AutoGenerateRemindersRequest, GenerateCheckupPlanRequest,
    ReminderType, ReminderStatus, CheckupPlanStatus
)
from app.services.auth import get_current_user
from app.models.user import User

router = APIRouter(prefix="/api/v1/reminders", tags=["reminders"])


# ==========================================
# Reminder Endpoints
# ==========================================

@router.post("", response_model=ReminderResponse, status_code=status.HTTP_201_CREATED)
async def create_reminder(
    reminder_data: ReminderCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new reminder"""
    service = ReminderService(db)
    
    reminder = await service.create_reminder(
        user_id=current_user.id,
        reminder_type=reminder_data.reminder_type,
        title=reminder_data.title,
        scheduled_at=reminder_data.scheduled_at,
        description=reminder_data.description,
        repeat_rule=reminder_data.repeat_rule,
        repeat_config=reminder_data.repeat_config,
        pregnancy_id=reminder_data.pregnancy_id,
        is_auto_generated=False
    )
    
    return reminder


@router.get("", response_model=ReminderListResponse)
async def get_reminders(
    status: Optional[ReminderStatus] = Query(None, description="Filter by status"),
    reminder_type: Optional[ReminderType] = Query(None, description="Filter by type"),
    pregnancy_id: Optional[UUID] = Query(None, description="Filter by pregnancy"),
    start_date: Optional[datetime] = Query(None, description="Start date filter"),
    end_date: Optional[datetime] = Query(None, description="End date filter"),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all reminders for the current user"""
    service = ReminderService(db)
    
    reminders = await service.get_reminders_by_user(
        user_id=current_user.id,
        status=status,
        reminder_type=reminder_type,
        pregnancy_id=pregnancy_id,
        start_date=start_date,
        end_date=end_date,
        limit=limit,
        offset=offset
    )
    
    # Count pending reminders
    pending_count = sum(1 for r in reminders if r.status == ReminderStatus.PENDING.value)
    
    return ReminderListResponse(
        reminders=reminders,
        total=len(reminders),
        pending_count=pending_count
    )


@router.get("/{reminder_id}", response_model=ReminderResponse)
async def get_reminder(
    reminder_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific reminder by ID"""
    service = ReminderService(db)
    
    reminder = await service.get_reminder_by_id(reminder_id, current_user.id)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    return reminder


@router.put("/{reminder_id}", response_model=ReminderResponse)
async def update_reminder(
    reminder_id: UUID,
    reminder_data: ReminderUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a reminder"""
    service = ReminderService(db)
    
    reminder = await service.get_reminder_by_id(reminder_id, current_user.id)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    update_data = reminder_data.dict(exclude_unset=True)
    updated_reminder = await service.update_reminder(reminder, **update_data)
    
    return updated_reminder


@router.delete("/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_reminder(
    reminder_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a reminder"""
    service = ReminderService(db)
    
    reminder = await service.get_reminder_by_id(reminder_id, current_user.id)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    await service.delete_reminder(reminder)


@router.post("/{reminder_id}/mark-read", response_model=ReminderResponse)
async def mark_reminder_read(
    reminder_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark a reminder as read"""
    service = ReminderService(db)
    
    reminder = await service.get_reminder_by_id(reminder_id, current_user.id)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    return await service.mark_reminder_read(reminder)


@router.post("/{reminder_id}/complete", response_model=ReminderResponse)
async def mark_reminder_completed(
    reminder_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark a reminder as completed"""
    service = ReminderService(db)
    
    reminder = await service.get_reminder_by_id(reminder_id, current_user.id)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    return await service.mark_reminder_completed(reminder)


@router.post("/{reminder_id}/skip", response_model=ReminderResponse)
async def mark_reminder_skipped(
    reminder_id: UUID,
    reason: Optional[str] = Query(None, description="Reason for skipping"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark a reminder as skipped"""
    service = ReminderService(db)
    
    reminder = await service.get_reminder_by_id(reminder_id, current_user.id)
    
    if not reminder:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Reminder not found"
        )
    
    return await service.mark_reminder_skipped(reminder, reason)


@router.post("/auto-generate", response_model=List[ReminderResponse])
async def auto_generate_reminders(
    request: AutoGenerateRemindersRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Automatically generate reminders for a pregnancy"""
    from app.models.pregnancy import Pregnancy
    from sqlalchemy import select
    
    # Verify pregnancy belongs to user
    query = select(Pregnancy).where(
        Pregnancy.id == request.pregnancy_id,
        Pregnancy.user_id == current_user.id
    )
    result = await db.execute(query)
    pregnancy = result.scalar_one_or_none()
    
    if not pregnancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregnancy not found"
        )
    
    generator = AutoReminderGenerator(db)
    reminders = await generator.generate_pregnancy_reminders(current_user.id, pregnancy)
    
    return reminders


# ==========================================
# Prenatal Checkup Plan Endpoints
# ==========================================

@router.post("/checkup-plans/generate", response_model=List[CheckupPlanResponse])
async def generate_checkup_plan(
    request: GenerateCheckupPlanRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Generate a prenatal checkup plan based on due date"""
    from app.models.pregnancy import Pregnancy
    from sqlalchemy import select
    
    # Verify pregnancy belongs to user
    query = select(Pregnancy).where(
        Pregnancy.id == request.pregnancy_id,
        Pregnancy.user_id == current_user.id
    )
    result = await db.execute(query)
    pregnancy = result.scalar_one_or_none()
    
    if not pregnancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregnancy not found"
        )
    
    service = PrenatalCheckupService(db)
    plans = await service.generate_checkup_plan(
        pregnancy_id=request.pregnancy_id,
        due_date=request.due_date
    )
    
    return plans


@router.get("/checkup-plans", response_model=CheckupPlanListResponse)
async def get_checkup_plans(
    pregnancy_id: UUID = Query(..., description="Pregnancy ID"),
    status: Optional[CheckupPlanStatus] = Query(None, description="Filter by status"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get checkup plans for a pregnancy"""
    from app.models.pregnancy import Pregnancy
    from sqlalchemy import select
    
    # Verify pregnancy belongs to user
    query = select(Pregnancy).where(
        Pregnancy.id == pregnancy_id,
        Pregnancy.user_id == current_user.id
    )
    result = await db.execute(query)
    pregnancy = result.scalar_one_or_none()
    
    if not pregnancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregnancy not found"
        )
    
    service = PrenatalCheckupService(db)
    plans = await service.get_checkup_plans_by_pregnancy(pregnancy_id, status)
    
    completed_count = sum(1 for p in plans if p.status == CheckupPlanStatus.COMPLETED.value)
    upcoming_count = sum(1 for p in plans if p.status == CheckupPlanStatus.PLANNED.value)
    
    return CheckupPlanListResponse(
        plans=plans,
        total=len(plans),
        completed_count=completed_count,
        upcoming_count=upcoming_count
    )


@router.get("/checkup-plans/{plan_id}", response_model=CheckupPlanResponse)
async def get_checkup_plan(
    plan_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific checkup plan"""
    from app.models.pregnancy import Pregnancy
    from sqlalchemy import select, and_
    
    # Get the plan
    from app.models.reminder import PrenatalCheckupPlan
    query = select(PrenatalCheckupPlan).where(PrenatalCheckupPlan.id == plan_id)
    result = await db.execute(query)
    plan = result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Checkup plan not found"
        )
    
    # Verify pregnancy belongs to user
    pregnancy_query = select(Pregnancy).where(
        Pregnancy.id == plan.pregnancy_id,
        Pregnancy.user_id == current_user.id
    )
    pregnancy_result = await db.execute(pregnancy_query)
    pregnancy = pregnancy_result.scalar_one_or_none()
    
    if not pregnancy:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return plan


@router.put("/checkup-plans/{plan_id}", response_model=CheckupPlanResponse)
async def update_checkup_plan(
    plan_id: UUID,
    plan_data: CheckupPlanUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a checkup plan"""
    from app.models.pregnancy import Pregnancy
    from sqlalchemy import select, and_
    from app.models.reminder import PrenatalCheckupPlan
    
    # Get the plan
    query = select(PrenatalCheckupPlan).where(PrenatalCheckupPlan.id == plan_id)
    result = await db.execute(query)
    plan = result.scalar_one_or_none()
    
    if not plan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Checkup plan not found"
        )
    
    # Verify pregnancy belongs to user
    pregnancy_query = select(Pregnancy).where(
        Pregnancy.id == plan.pregnancy_id,
        Pregnancy.user_id == current_user.id
    )
    pregnancy_result = await db.execute(pregnancy_query)
    pregnancy = pregnancy_result.scalar_one_or_none()
    
    if not pregnancy:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    service = PrenatalCheckupService(db)
    update_data = plan_data.dict(exclude_unset=True)
    updated_plan = await service.update_checkup_plan(plan, **update_data)
    
    return updated_plan


@router.get("/templates/checkup", response_model=List[CheckupPlanTemplateResponse])
async def get_checkup_templates(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all checkup plan templates"""
    service = PrenatalCheckupService(db)
    templates = await service.get_checkup_templates()
    return templates


@router.get("/templates/medication", response_model=List[MedicationTemplateResponse])
async def get_medication_templates(
    gestational_week: Optional[int] = Query(None, description="Filter by gestational week"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get medication templates"""
    service = PrenatalCheckupService(db)
    templates = await service.get_medication_templates(gestational_week)
    return templates
