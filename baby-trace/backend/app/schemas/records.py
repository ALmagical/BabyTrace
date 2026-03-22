"""
Record Schemas (Weight, Checkup, Baby Kick, Contraction)
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any
from datetime import date, datetime
import json


# ==========================================
# Weight Log Schemas
# ==========================================
class WeightLogCreate(BaseModel):
    """创建体重记录"""
    pregnancy_id: str
    weight: float = Field(..., gt=0, description="体重值")
    unit: str = Field(default='kg', description="单位：kg 或 jin")
    recorded_at: date = Field(default_factory=date.today, description="记录日期")
    notes: Optional[str] = Field(None, max_length=500, description="备注")
    
    @field_validator('unit')
    @classmethod
    def validate_unit(cls, v):
        if v not in ['kg', 'jin']:
            raise ValueError('单位必须是 kg 或 jin')
        return v


class WeightLogUpdate(BaseModel):
    """更新体重记录"""
    weight: Optional[float] = Field(None, gt=0)
    unit: Optional[str] = None
    notes: Optional[str] = None
    
    @field_validator('unit')
    @classmethod
    def validate_unit(cls, v):
        if v and v not in ['kg', 'jin']:
            raise ValueError('单位必须是 kg 或 jin')
        return v


class WeightLogResponse(BaseModel):
    """体重记录响应"""
    id: str
    pregnancy_id: str
    weight: float
    unit: str
    recorded_at: date
    notes: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class WeightStatsResponse(BaseModel):
    """体重统计数据"""
    total_records: int
    first_weight: Optional[float] = None
    last_weight: Optional[float] = None
    total_gain: Optional[float] = None
    weekly_gain: Optional[float] = None
    average_weekly_gain: Optional[float] = None
    min_weight: Optional[float] = None
    max_weight: Optional[float] = None
    recommended_gain_range: Dict[str, float] = None
    current_week: Optional[int] = None


# ==========================================
# Checkup Record Schemas
# ==========================================
class CheckupRecordCreate(BaseModel):
    """创建产检记录"""
    pregnancy_id: str
    checkup_type: str = Field(..., max_length=100, description="产检类型")
    hospital: Optional[str] = Field(None, max_length=200, description="医院")
    doctor: Optional[str] = Field(None, max_length=100, description="医生")
    gestational_week: Optional[int] = Field(None, ge=1, le=42, description="孕周")
    baby_heartbeat: Optional[int] = Field(None, ge=60, le=200, description="胎心率")
    baby_weight_estimate: Optional[int] = Field(None, gt=0, description="胎儿预估体重 (g)")
    fundal_height: Optional[float] = Field(None, gt=0, description="宫高 (cm)")
    blood_pressure: Optional[str] = Field(None, max_length=20, description="血压")
    urine_test: Optional[Dict[str, Any]] = Field(None, description="尿检结果")
    blood_test: Optional[Dict[str, Any]] = Field(None, description="血检结果")
    ultrasound_findings: Optional[str] = Field(None, description="B 超结果")
    abnormal_indicators: Optional[Dict[str, Any]] = Field(None, description="异常指标")
    recommendations: Optional[str] = Field(None, description="医生建议")
    next_checkup_date: Optional[date] = Field(None, description="下次产检日期")
    report_images: Optional[List[str]] = Field(default=[], description="报告图片 URLs")
    recorded_at: date = Field(default_factory=date.today, description="检查日期")


class CheckupRecordUpdate(BaseModel):
    """更新产检记录"""
    checkup_type: Optional[str] = None
    hospital: Optional[str] = None
    doctor: Optional[str] = None
    gestational_week: Optional[int] = None
    baby_heartbeat: Optional[int] = None
    baby_weight_estimate: Optional[int] = None
    fundal_height: Optional[float] = None
    blood_pressure: Optional[str] = None
    urine_test: Optional[Dict[str, Any]] = None
    blood_test: Optional[Dict[str, Any]] = None
    ultrasound_findings: Optional[str] = None
    abnormal_indicators: Optional[Dict[str, Any]] = None
    recommendations: Optional[str] = None
    next_checkup_date: Optional[date] = None
    report_images: Optional[List[str]] = None


class CheckupRecordResponse(BaseModel):
    """产检记录响应"""
    id: str
    pregnancy_id: str
    checkup_type: str
    hospital: Optional[str]
    doctor: Optional[str]
    gestational_week: Optional[int]
    baby_heartbeat: Optional[int]
    baby_weight_estimate: Optional[int]
    fundal_height: Optional[float]
    blood_pressure: Optional[str]
    urine_test: Optional[Dict[str, Any]]
    blood_test: Optional[Dict[str, Any]]
    ultrasound_findings: Optional[str]
    abnormal_indicators: Optional[Dict[str, Any]]
    recommendations: Optional[str]
    next_checkup_date: Optional[date]
    report_images: List[str]
    recorded_at: date
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ==========================================
# Baby Kick Count Schemas
# ==========================================
class BabyKickCountCreate(BaseModel):
    """创建胎动计数"""
    pregnancy_id: str
    kick_count: int = Field(..., ge=0, description="胎动次数")
    duration_minutes: int = Field(..., gt=0, le=180, description="计数时长 (分钟)")
    session_type: str = Field(default='manual', description="计数类型：manual, timed")
    start_time: datetime = Field(default_factory=datetime.now, description="开始时间")
    end_time: Optional[datetime] = None
    notes: Optional[str] = Field(None, max_length=500, description="备注")
    
    @field_validator('session_type')
    @classmethod
    def validate_session_type(cls, v):
        if v not in ['manual', 'timed']:
            raise ValueError('计数类型必须是 manual 或 timed')
        return v


class BabyKickCountResponse(BaseModel):
    """胎动计数响应"""
    id: str
    pregnancy_id: str
    kick_count: int
    duration_minutes: int
    session_type: str
    start_time: datetime
    end_time: datetime
    notes: Optional[str]
    created_at: datetime
    kicks_per_hour: float
    
    class Config:
        from_attributes = True


class BabyKickStatsResponse(BaseModel):
    """胎动统计数据"""
    total_sessions: int
    total_kicks: int
    average_kicks_per_hour: float
    average_daily_kicks: float
    last_24h_kicks: int
    last_7d_average: float
    trend: str  # increasing, decreasing, stable
    warning: Optional[str] = None  # 异常提醒


# ==========================================
# Contraction Record Schemas
# ==========================================
class ContractionRecordCreate(BaseModel):
    """创建宫缩记录"""
    pregnancy_id: str
    start_time: datetime = Field(default_factory=datetime.now, description="开始时间")
    end_time: Optional[datetime] = None
    duration_seconds: Optional[int] = Field(None, ge=0, description="持续时间 (秒)")
    intensity: Optional[int] = Field(None, ge=1, le=10, description="强度 (1-10)")
    interval_seconds: Optional[int] = Field(None, ge=0, description="间隔时间 (秒)")
    notes: Optional[str] = Field(None, max_length=500, description="备注")
    is_active: bool = Field(default=False, description="是否正在进行")


class ContractionRecordUpdate(BaseModel):
    """更新宫缩记录"""
    end_time: Optional[datetime] = None
    duration_seconds: Optional[int] = None
    intensity: Optional[int] = None
    interval_seconds: Optional[int] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class ContractionRecordResponse(BaseModel):
    """宫缩记录响应"""
    id: str
    pregnancy_id: str
    start_time: datetime
    end_time: Optional[datetime]
    duration_seconds: Optional[int]
    intensity: Optional[int]
    interval_seconds: Optional[int]
    notes: Optional[str]
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class ContractionStatsResponse(BaseModel):
    """宫缩统计数据"""
    total_contractions: int
    active_contractions: int
    average_duration_seconds: float
    average_interval_seconds: float
    average_intensity: float
    regular_pattern: bool  # 是否有规律
    labor_warning: Optional[str] = None  # 临产预警
    last_hour_count: int
    pattern_description: Optional[str] = None


# ==========================================
# Checkup Template Schemas
# ==========================================
class CheckupTemplateResponse(BaseModel):
    """产检项目模板响应"""
    id: str
    name: str
    category: str
    description: Optional[str]
    normal_range_min: Optional[float]
    normal_range_max: Optional[float]
    unit: Optional[str]
    is_common: bool
    sort_order: int
    
    class Config:
        from_attributes = True


# ==========================================
# Combined Stats Response
# ==========================================
class HealthStatsResponse(BaseModel):
    """综合健康统计数据"""
    weight_stats: Optional[WeightStatsResponse] = None
    kick_stats: Optional[BabyKickStatsResponse] = None
    contraction_stats: Optional[ContractionStatsResponse] = None
    upcoming_checkup: Optional[date] = None
    last_checkup_date: Optional[date] = None
