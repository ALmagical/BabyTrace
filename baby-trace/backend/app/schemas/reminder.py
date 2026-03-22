"""
Reminder Schemas
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, date
from uuid import UUID
from enum import Enum


class ReminderType(str, Enum):
    CHECKUP = "checkup"
    KICK_COUNT = "kick_count"
    MEDICATION = "medication"
    OTHER = "other"


class RepeatRule(str, Enum):
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
    CUSTOM = "custom"


class ReminderStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    READ = "read"
    COMPLETED = "completed"
    SKIPPED = "skipped"


class CheckupPlanStatus(str, Enum):
    PLANNED = "planned"
    SCHEDULED = "scheduled"
    COMPLETED = "completed"
    SKIPPED = "skipped"


# ==========================================
# Reminder Schemas
# ==========================================

class ReminderBase(BaseModel):
    reminder_type: ReminderType
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    scheduled_at: datetime
    repeat_rule: Optional[RepeatRule] = None
    repeat_config: Optional[Dict[str, Any]] = None


class ReminderCreate(ReminderBase):
    pregnancy_id: Optional[UUID] = None


class ReminderUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    scheduled_at: Optional[datetime] = None
    repeat_rule: Optional[RepeatRule] = None
    repeat_config: Optional[Dict[str, Any]] = None
    status: Optional[ReminderStatus] = None


class ReminderResponse(ReminderBase):
    id: UUID
    user_id: UUID
    pregnancy_id: Optional[UUID] = None
    status: ReminderStatus
    is_auto_generated: bool
    sent_at: Optional[datetime] = None
    read_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    skipped_at: Optional[datetime] = None
    skip_reason: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class ReminderListResponse(BaseModel):
    reminders: List[ReminderResponse]
    total: int
    pending_count: int


# ==========================================
# Reminder Log Schemas
# ==========================================

class ReminderLogBase(BaseModel):
    action: str
    channel: Optional[str] = None
    result: Optional[str] = None
    error_message: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class ReminderLogResponse(ReminderLogBase):
    id: UUID
    reminder_id: UUID
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==========================================
# Prenatal Checkup Plan Schemas
# ==========================================

class CheckupPlanBase(BaseModel):
    gestational_week: int = Field(..., ge=0, le=42)
    checkup_type: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None
    recommended_date: Optional[date] = None
    actual_date: Optional[date] = None
    appointment_time: Optional[datetime] = None
    hospital: Optional[str] = Field(None, max_length=200)
    doctor: Optional[str] = Field(None, max_length=100)
    status: CheckupPlanStatus = CheckupPlanStatus.PLANNED
    notes: Optional[str] = None
    checkup_record_id: Optional[UUID] = None
    is_mandatory: bool = True


class CheckupPlanCreate(CheckupPlanBase):
    pregnancy_id: UUID


class CheckupPlanUpdate(BaseModel):
    gestational_week: Optional[int] = Field(None, ge=0, le=42)
    checkup_type: Optional[str] = None
    description: Optional[str] = None
    recommended_date: Optional[date] = None
    actual_date: Optional[date] = None
    appointment_time: Optional[datetime] = None
    hospital: Optional[str] = None
    doctor: Optional[str] = None
    status: Optional[CheckupPlanStatus] = None
    notes: Optional[str] = None
    checkup_record_id: Optional[UUID] = None
    is_mandatory: Optional[bool] = None


class CheckupPlanResponse(CheckupPlanBase):
    id: UUID
    pregnancy_id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class CheckupPlanTemplateResponse(BaseModel):
    id: UUID
    gestational_week_start: int
    gestational_week_end: int
    checkup_type: str
    title: str
    description: Optional[str] = None
    preparation_items: Optional[List[str]] = None
    is_mandatory: bool
    priority: int
    
    class Config:
        from_attributes = True


class CheckupPlanWithTemplate(CheckupPlanResponse):
    template: Optional[CheckupPlanTemplateResponse] = None


class CheckupPlanListResponse(BaseModel):
    plans: List[CheckupPlanResponse]
    total: int
    completed_count: int
    upcoming_count: int


# ==========================================
# Medication Template Schemas
# ==========================================

class MedicationTemplateResponse(BaseModel):
    id: UUID
    name: str
    category: str
    description: Optional[str] = None
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    gestational_week_start: Optional[int] = None
    gestational_week_end: Optional[int] = None
    is_common: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==========================================
# Auto-Generation Request Schemas
# ==========================================

class AutoGenerateRemindersRequest(BaseModel):
    pregnancy_id: UUID
    generate_checkup: bool = True
    generate_medication: bool = True
    generate_kick_count: bool = True


class GenerateCheckupPlanRequest(BaseModel):
    pregnancy_id: UUID
    due_date: date
    last_period_date: Optional[date] = None
