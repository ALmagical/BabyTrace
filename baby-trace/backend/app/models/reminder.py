"""
Reminder Models
"""
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Date, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID, JSONB
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.db.base import Base


class Reminder(Base):
    __tablename__ = "reminders"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(PG_UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    pregnancy_id = Column(PG_UUID(as_uuid=True), ForeignKey("pregnancies.id"), nullable=True, index=True)
    
    # Reminder type: checkup, kick_count, medication, other
    reminder_type = Column(String(20), nullable=False)
    
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Scheduling
    scheduled_at = Column(DateTime(timezone=True), nullable=False, index=True)
    repeat_rule = Column(String(20), nullable=True)  # none, daily, weekly, custom
    repeat_config = Column(JSONB, nullable=True)  # Custom repeat configuration
    
    # Status: pending, sent, read, completed, skipped
    status = Column(String(20), server_default='pending', nullable=False, index=True)
    
    # Metadata
    is_auto_generated = Column(Boolean, server_default='false', nullable=False)
    
    # Timestamps
    sent_at = Column(DateTime(timezone=True), nullable=True)
    read_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    skipped_at = Column(DateTime(timezone=True), nullable=True)
    skip_reason = Column(String(200), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    pregnancy = relationship("Pregnancy", backref="reminders")
    logs = relationship("ReminderLog", backref="reminder", cascade="all, delete-orphan")


class ReminderLog(Base):
    __tablename__ = "reminder_logs"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reminder_id = Column(PG_UUID(as_uuid=True), ForeignKey("reminders.id"), nullable=False, index=True)
    
    # Action: created, sent, read, completed, skipped
    action = Column(String(50), nullable=False)
    
    # Channel: push, sms, email, in_app
    channel = Column(String(50), nullable=True)
    
    # Result: success, failed
    result = Column(String(20), nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Additional metadata
    metadata = Column(JSONB, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class PrenatalCheckupPlan(Base):
    __tablename__ = "prenatal_checkup_plans"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pregnancy_id = Column(PG_UUID(as_uuid=True), ForeignKey("pregnancies.id"), nullable=False, index=True)
    
    # Checkup schedule
    gestational_week = Column(Integer, nullable=False, index=True)
    checkup_type = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    
    # Dates
    recommended_date = Column(Date, nullable=True)
    actual_date = Column(Date, nullable=True)
    appointment_time = Column(DateTime(timezone=True), nullable=True)
    
    # Details
    hospital = Column(String(200), nullable=True)
    doctor = Column(String(100), nullable=True)
    
    # Status: planned, scheduled, completed, skipped
    status = Column(String(20), server_default='planned', nullable=False, index=True)
    notes = Column(Text, nullable=True)
    
    # Link to actual checkup record
    checkup_record_id = Column(PG_UUID(as_uuid=True), nullable=True)
    
    is_mandatory = Column(Boolean, server_default='true', nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    pregnancy = relationship("Pregnancy", backref="checkup_plans")


class CheckupPlanTemplate(Base):
    __tablename__ = "checkup_plan_templates"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Gestational week range
    gestational_week_start = Column(Integer, nullable=False)
    gestational_week_end = Column(Integer, nullable=False)
    
    checkup_type = Column(String(100), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    
    # Preparation items (JSON array)
    preparation_items = Column(Text, nullable=True)
    
    is_mandatory = Column(Boolean, server_default='true', nullable=False)
    priority = Column(Integer, server_default='1', nullable=False)


class MedicationTemplate(Base):
    __tablename__ = "medication_templates"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    name = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False)  # supplement, prescription, vitamin
    description = Column(Text, nullable=True)
    dosage = Column(String(100), nullable=True)
    frequency = Column(String(50), nullable=True)  # daily, twice_daily, weekly
    
    # Applicable gestational week range
    gestational_week_start = Column(Integer, nullable=True)
    gestational_week_end = Column(Integer, nullable=True)
    
    is_common = Column(Boolean, server_default='true', nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
