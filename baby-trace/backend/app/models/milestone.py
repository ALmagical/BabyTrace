"""
Pregnancy Milestone Model
"""
from sqlalchemy import Column, String, Integer, Text, Date
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.sql import func
import uuid

from app.db.base import Base


class PregnancyMilestone(Base):
    """Pre-defined pregnancy milestones for each week"""
    __tablename__ = "pregnancy_milestones"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    week = Column(Integer, nullable=False, index=True, unique=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    baby_size_comparison = Column(String(100))  # e.g., "玉米", "苹果"
    baby_length_cm = Column(Integer)  # in centimeters
    baby_weight_grams = Column(Integer)  # in grams
    development_highlights = Column(Text)  # Key development points
    mom_changes = Column(Text)  # Changes for the mother
    checkup_reminders = Column(Text)  # Upcoming checkups
    created_at = Column(Date, server_default=func.now())
    updated_at = Column(Date, server_default=func.now(), onupdate=func.now())
