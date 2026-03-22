"""
Pregnancy Pydantic Schemas
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date, datetime
import re


class PregnancyCreate(BaseModel):
    """Schema for creating a pregnancy record"""
    last_period_date: date = Field(..., description="末次月经日期")
    baby_name: Optional[str] = Field(None, min_length=1, max_length=50, description="宝宝小名")
    
    @field_validator('baby_name')
    @classmethod
    def validate_baby_name(cls, v):
        if v and not re.match(r'^[\u4e00-\u9fa5a-zA-Z0-9]+$', v):
            raise ValueError('宝宝小名只能包含中文、英文或数字')
        return v


class PregnancyUpdate(BaseModel):
    """Schema for updating a pregnancy record"""
    baby_name: Optional[str] = Field(None, max_length=50, description="宝宝小名")
    status: Optional[str] = Field(None, description="状态：active, completed, terminated")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        if v and v not in ['active', 'completed', 'terminated']:
            raise ValueError('状态必须是 active, completed 或 terminated')
        return v


class PregnancyResponse(BaseModel):
    """Pregnancy response schema"""
    id: str
    user_id: str
    due_date: date
    last_period_date: date
    current_week: int
    current_day: int  # 0-6, days within current week
    pregnancy_stage: str  # early, middle, late
    days_until_due: int
    status: str
    baby_name: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class PregnancyMilestoneResponse(BaseModel):
    """Pregnancy milestone response schema"""
    week: int
    title: str
    description: str
    baby_size_comparison: Optional[str]
    baby_length_cm: Optional[int]
    baby_weight_grams: Optional[int]
    development_highlights: Optional[str]
    mom_changes: Optional[str]
    checkup_reminders: Optional[str]
    
    class Config:
        from_attributes = True


class PregnancyStageInfo(BaseModel):
    """Pregnancy stage information"""
    stage: str
    stage_name: str
    week_range: str
    description: str
