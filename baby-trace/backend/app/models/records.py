"""
Record Models (Weight, Checkup, Baby Kick, Contraction)
"""
from sqlalchemy import Column, String, Integer, Float, Boolean, Date, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.sql import func
import uuid
from datetime import datetime, date
from typing import Optional, List, Dict, Any

from app.db.base import Base


class WeightLog(Base):
    """体重记录模型"""
    __tablename__ = "weight_logs"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pregnancy_id = Column(PG_UUID(as_uuid=True), ForeignKey("pregnancies.id"), nullable=False, index=True)
    weight = Column(Float, nullable=False)
    unit = Column(String(10), server_default='kg', nullable=False)  # kg or jin
    recorded_at = Column(Date, nullable=False, index=True)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "pregnancy_id": str(self.pregnancy_id),
            "weight": self.weight,
            "unit": self.unit,
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
    
    @classmethod
    def calculate_preferred_unit(cls, weight_kg: float) -> str:
        """根据体重值推荐合适的单位"""
        return "kg" if weight_kg >= 1 else "jin"


class CheckupRecord(Base):
    """产检记录模型"""
    __tablename__ = "checkup_records"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pregnancy_id = Column(PG_UUID(as_uuid=True), ForeignKey("pregnancies.id"), nullable=False, index=True)
    checkup_type = Column(String(100), nullable=False)  # 产检类型：常规检查、NT 检查、大排畸等
    hospital = Column(String(200))
    doctor = Column(String(100))
    gestational_week = Column(Integer)  # 孕周
    baby_heartbeat = Column(Integer)  # 胎心率 (bpm)
    baby_weight_estimate = Column(Integer)  # 胎儿预估体重 (g)
    fundal_height = Column(Float)  # 宫高 (cm)
    blood_pressure = Column(String(20))  # 血压 (e.g., "120/80")
    urine_test = Column(Text)  # 尿检结果 JSON
    blood_test = Column(Text)  # 血检结果 JSON
    ultrasound_findings = Column(Text)  # B 超结果
    abnormal_indicators = Column(Text)  # 异常指标 JSON
    recommendations = Column(Text)  # 医生建议
    next_checkup_date = Column(Date)  # 下次产检日期
    report_images = Column(Text)  # 报告图片 URLs (JSON array)
    recorded_at = Column(Date, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def to_dict(self) -> Dict[str, Any]:
        import json
        return {
            "id": str(self.id),
            "pregnancy_id": str(self.pregnancy_id),
            "checkup_type": self.checkup_type,
            "hospital": self.hospital,
            "doctor": self.doctor,
            "gestational_week": self.gestational_week,
            "baby_heartbeat": self.baby_heartbeat,
            "baby_weight_estimate": self.baby_weight_estimate,
            "fundal_height": self.fundal_height,
            "blood_pressure": self.blood_pressure,
            "urine_test": json.loads(self.urine_test) if self.urine_test else None,
            "blood_test": json.loads(self.blood_test) if self.blood_test else None,
            "ultrasound_findings": self.ultrasound_findings,
            "abnormal_indicators": json.loads(self.abnormal_indicators) if self.abnormal_indicators else None,
            "recommendations": self.recommendations,
            "next_checkup_date": self.next_checkup_date.isoformat() if self.next_checkup_date else None,
            "report_images": json.loads(self.report_images) if self.report_images else [],
            "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class BabyKickCount(Base):
    """胎动计数模型"""
    __tablename__ = "baby_kick_counts"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pregnancy_id = Column(PG_UUID(as_uuid=True), ForeignKey("pregnancies.id"), nullable=False, index=True)
    kick_count = Column(Integer, nullable=False)  # 胎动次数
    duration_minutes = Column(Integer, nullable=False)  # 计数时长 (分钟)
    session_type = Column(String(20), server_default='manual', nullable=False)  # manual, timed
    start_time = Column(DateTime(timezone=True), nullable=False, index=True)
    end_time = Column(DateTime(timezone=True), nullable=False)
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "pregnancy_id": str(self.pregnancy_id),
            "kick_count": self.kick_count,
            "duration_minutes": self.duration_minutes,
            "session_type": self.session_type,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "notes": self.notes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
    
    @property
    def kicks_per_hour(self) -> float:
        """计算每小时胎动次数"""
        if self.duration_minutes == 0:
            return 0
        return (self.kick_count / self.duration_minutes) * 60


class ContractionRecord(Base):
    """宫缩记录模型"""
    __tablename__ = "contraction_records"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    pregnancy_id = Column(PG_UUID(as_uuid=True), ForeignKey("pregnancies.id"), nullable=False, index=True)
    start_time = Column(DateTime(timezone=True), nullable=False, index=True)
    end_time = Column(DateTime(timezone=True))
    duration_seconds = Column(Integer)  # 持续时间 (秒)
    intensity = Column(Integer)  # 强度 (1-10)
    interval_seconds = Column(Integer)  # 与上次宫缩间隔 (秒)
    notes = Column(Text)
    is_active = Column(Boolean, server_default='false', nullable=False, index=True)  # 是否正在进行
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "pregnancy_id": str(self.pregnancy_id),
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": self.duration_seconds,
            "intensity": self.intensity,
            "interval_seconds": self.interval_seconds,
            "notes": self.notes,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class CheckupTemplate(Base):
    """产检项目模板模型"""
    __tablename__ = "checkup_templates"
    
    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    category = Column(String(50), nullable=False)  # blood, urine, ultrasound, physical
    description = Column(Text)
    normal_range_min = Column(Float)
    normal_range_max = Column(Float)
    unit = Column(String(20))
    is_common = Column(Boolean, server_default='true', nullable=False)
    sort_order = Column(Integer, server_default='0', nullable=False)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": str(self.id),
            "name": self.name,
            "category": self.category,
            "description": self.description,
            "normal_range_min": self.normal_range_min,
            "normal_range_max": self.normal_range_max,
            "unit": self.unit,
            "is_common": self.is_common,
            "sort_order": self.sort_order,
        }
