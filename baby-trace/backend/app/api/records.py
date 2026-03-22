"""
Records API Routes (Weight, Checkup, Baby Kick, Contraction)
"""
from fastapi import APIRouter, HTTPException, status, Depends, Query, Path
from sqlalchemy.orm import Session
from sqlalchemy import and_, func, desc, extract
from typing import Optional, List
from datetime import date, datetime, timedelta
import json

from app.db.session import get_db
from app.models.records import WeightLog, CheckupRecord, BabyKickCount, ContractionRecord, CheckupTemplate
from app.models.pregnancy import Pregnancy
from app.schemas.records import (
    WeightLogCreate, WeightLogUpdate, WeightLogResponse, WeightStatsResponse,
    CheckupRecordCreate, CheckupRecordUpdate, CheckupRecordResponse,
    BabyKickCountCreate, BabyKickCountResponse, BabyKickStatsResponse,
    ContractionRecordCreate, ContractionRecordUpdate, ContractionRecordResponse, ContractionStatsResponse,
    CheckupTemplateResponse, HealthStatsResponse
)

router = APIRouter()


# ==========================================
# Helper Functions
# ==========================================
def get_pregnancy_or_404(db: Session, pregnancy_id: str) -> Pregnancy:
    """获取孕产记录或抛出 404"""
    pregnancy = db.query(Pregnancy).filter(Pregnancy.id == pregnancy_id).first()
    if not pregnancy:
        raise HTTPException(status_code=404, detail="孕产记录不存在")
    return pregnancy


def calculate_weight_recommendation(current_week: int, pre_pregnancy_bmi: Optional[float] = None) -> dict:
    """计算推荐增重范围 (基于 IOM 指南)"""
    # 默认按正常 BMI (18.5-24.9) 计算
    if pre_pregnancy_bmi is None or pre_pregnancy_bmi >= 18.5:
        total_gain_min, total_gain_max = 11.5, 16.0  # kg
        weekly_gain = 0.42  # kg/week (second and third trimester)
    elif pre_pregnancy_bmi >= 25:
        total_gain_min, total_gain_max = 7.0, 11.5
        weekly_gain = 0.28
    else:  # underweight
        total_gain_min, total_gain_max = 12.5, 18.0
        weekly_gain = 0.51
    
    # 根据孕周计算推荐范围
    if current_week < 13:
        # 孕早期增重较少
        recommended_min = 0.5
        recommended_max = 2.0
    else:
        # 孕中晚期按周计算
        weeks_since_first_trimester = current_week - 12
        recommended_min = 0.5 + (weeks_since_first_trimester * weekly_gain * 0.8)
        recommended_max = 2.0 + (weeks_since_first_trimester * weekly_gain * 1.2)
    
    return {
        "total_gain_min": total_gain_min,
        "total_gain_max": total_gain_max,
        "current_recommended_min": round(recommended_min, 1),
        "current_recommended_max": round(recommended_max, 1),
        "weekly_gain": round(weekly_gain, 2)
    }


# ==========================================
# Weight Log Endpoints
# ==========================================
@router.post("/weight", response_model=WeightLogResponse, status_code=status.HTTP_201_CREATED)
async def create_weight_log(
    log_data: WeightLogCreate,
    db: Session = Depends(get_db)
):
    """创建体重记录"""
    pregnancy = get_pregnancy_or_404(db, log_data.pregnancy_id)
    
    weight_log = WeightLog(
        pregnancy_id=pregnancy.id,
        weight=log_data.weight,
        unit=log_data.unit,
        recorded_at=log_data.recorded_at,
        notes=log_data.notes
    )
    db.add(weight_log)
    db.commit()
    db.refresh(weight_log)
    
    return weight_log


@router.get("/weight", response_model=List[WeightLogResponse])
async def list_weight_logs(
    pregnancy_id: str = Query(..., description="孕产 ID"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    db: Session = Depends(get_db)
):
    """获取体重记录列表"""
    get_pregnancy_or_404(db, pregnancy_id)
    
    query = db.query(WeightLog).filter(WeightLog.pregnancy_id == pregnancy_id)
    
    if start_date:
        query = query.filter(WeightLog.recorded_at >= start_date)
    if end_date:
        query = query.filter(WeightLog.recorded_at <= end_date)
    
    logs = query.order_by(desc(WeightLog.recorded_at)).all()
    return logs


@router.get("/weight/stats", response_model=WeightStatsResponse)
async def get_weight_stats(
    pregnancy_id: str = Query(..., description="孕产 ID"),
    db: Session = Depends(get_db)
):
    """获取体重统计数据"""
    pregnancy = get_pregnancy_or_404(db, pregnancy_id)
    
    # 获取所有体重记录
    logs = db.query(WeightLog).filter(
        WeightLog.pregnancy_id == pregnancy_id
    ).order_by(WeightLog.recorded_at).all()
    
    if not logs:
        return WeightStatsResponse(
            total_records=0,
            recommended_gain_range=calculate_weight_recommendation(pregnancy.current_week)
        )
    
    # 转换单位到 kg
    weights_kg = [
        log.weight if log.unit == 'kg' else log.weight / 2  # jin to kg
        for log in logs
    ]
    
    first_weight = weights_kg[0]
    last_weight = weights_kg[-1]
    total_gain = last_weight - first_weight
    
    # 计算周增重
    if len(logs) >= 2:
        first_date = logs[0].recorded_at
        last_date = logs[-1].recorded_at
        weeks_diff = max(1, (last_date - first_date).days / 7)
        weekly_gain = total_gain / weeks_diff
    else:
        weekly_gain = 0
    
    # 最近一周增重
    one_week_ago = date.today() - timedelta(days=7)
    recent_logs = [log for log in logs if log.recorded_at >= one_week_ago]
    if len(recent_logs) >= 2:
        weekly_gain_recent = (
            (recent_logs[-1].weight if recent_logs[-1].unit == 'kg' else recent_logs[-1].weight / 2) -
            (recent_logs[0].weight if recent_logs[0].unit == 'kg' else recent_logs[0].weight / 2)
        )
    else:
        weekly_gain_recent = 0
    
    return WeightStatsResponse(
        total_records=len(logs),
        first_weight=round(first_weight, 2),
        last_weight=round(last_weight, 2),
        total_gain=round(total_gain, 2),
        weekly_gain=round(weekly_gain_recent, 2),
        average_weekly_gain=round(weekly_gain, 2),
        min_weight=round(min(weights_kg), 2),
        max_weight=round(max(weights_kg), 2),
        recommended_gain_range=calculate_weight_recommendation(pregnancy.current_week),
        current_week=pregnancy.current_week
    )


@router.put("/weight/{log_id}", response_model=WeightLogResponse)
async def update_weight_log(
    log_id: str,
    update_data: WeightLogUpdate,
    db: Session = Depends(get_db)
):
    """更新体重记录"""
    log = db.query(WeightLog).filter(WeightLog.id == log_id).first()
    if not log:
        raise HTTPException(status_code=404, detail="体重记录不存在")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(log, field, value)
    
    db.commit()
    db.refresh(log)
    return log


@router.delete("/weight/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_weight_log(
    log_id: str,
    db: Session = Depends(get_db)
):
    """删除体重记录"""
    log = db.query(WeightLog).filter(WeightLog.id == log_id).first()
    if not log:
        raise HTTPException(status_code=404, detail="体重记录不存在")
    
    db.delete(log)
    db.commit()
    return None


# ==========================================
# Checkup Record Endpoints
# ==========================================
@router.post("/checkup", response_model=CheckupRecordResponse, status_code=status.HTTP_201_CREATED)
async def create_checkup_record(
    record_data: CheckupRecordCreate,
    db: Session = Depends(get_db)
):
    """创建产检记录"""
    pregnancy = get_pregnancy_or_404(db, record_data.pregnancy_id)
    
    checkup = CheckupRecord(
        pregnancy_id=pregnancy.id,
        checkup_type=record_data.checkup_type,
        hospital=record_data.hospital,
        doctor=record_data.doctor,
        gestational_week=record_data.gestational_week,
        baby_heartbeat=record_data.baby_heartbeat,
        baby_weight_estimate=record_data.baby_weight_estimate,
        fundal_height=record_data.fundal_height,
        blood_pressure=record_data.blood_pressure,
        urine_test=json.dumps(record_data.urine_test) if record_data.urine_test else None,
        blood_test=json.dumps(record_data.blood_test) if record_data.blood_test else None,
        ultrasound_findings=record_data.ultrasound_findings,
        abnormal_indicators=json.dumps(record_data.abnormal_indicators) if record_data.abnormal_indicators else None,
        recommendations=record_data.recommendations,
        next_checkup_date=record_data.next_checkup_date,
        report_images=json.dumps(record_data.report_images) if record_data.report_images else None,
        recorded_at=record_data.recorded_at
    )
    db.add(checkup)
    db.commit()
    db.refresh(checkup)
    
    return checkup


@router.get("/checkup", response_model=List[CheckupRecordResponse])
async def list_checkup_records(
    pregnancy_id: str = Query(..., description="孕产 ID"),
    db: Session = Depends(get_db)
):
    """获取产检记录列表"""
    get_pregnancy_or_404(db, pregnancy_id)
    
    records = db.query(CheckupRecord).filter(
        CheckupRecord.pregnancy_id == pregnancy_id
    ).order_by(desc(CheckupRecord.recorded_at)).all()
    
    return records


@router.get("/checkup/{record_id}", response_model=CheckupRecordResponse)
async def get_checkup_record(
    record_id: str,
    db: Session = Depends(get_db)
):
    """获取产检详情"""
    record = db.query(CheckupRecord).filter(CheckupRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="产检记录不存在")
    
    return record


@router.put("/checkup/{record_id}", response_model=CheckupRecordResponse)
async def update_checkup_record(
    record_id: str,
    update_data: CheckupRecordUpdate,
    db: Session = Depends(get_db)
):
    """更新产检记录"""
    record = db.query(CheckupRecord).filter(CheckupRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="产检记录不存在")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    # Handle JSON fields
    if 'urine_test' in update_dict and update_dict['urine_test'] is not None:
        update_dict['urine_test'] = json.dumps(update_dict['urine_test'])
    if 'blood_test' in update_dict and update_dict['blood_test'] is not None:
        update_dict['blood_test'] = json.dumps(update_dict['blood_test'])
    if 'abnormal_indicators' in update_dict and update_dict['abnormal_indicators'] is not None:
        update_dict['abnormal_indicators'] = json.dumps(update_dict['abnormal_indicators'])
    if 'report_images' in update_dict and update_dict['report_images'] is not None:
        update_dict['report_images'] = json.dumps(update_dict['report_images'])
    
    for field, value in update_dict.items():
        setattr(record, field, value)
    
    db.commit()
    db.refresh(record)
    return record


@router.delete("/checkup/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_checkup_record(
    record_id: str,
    db: Session = Depends(get_db)
):
    """删除产检记录"""
    record = db.query(CheckupRecord).filter(CheckupRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="产检记录不存在")
    
    db.delete(record)
    db.commit()
    return None


@router.get("/checkup/templates", response_model=List[CheckupTemplateResponse])
async def get_checkup_templates(
    category: Optional[str] = Query(None, description="类别：blood, urine, ultrasound, physical"),
    common_only: bool = Query(True, description="是否只显示常用项目"),
    db: Session = Depends(get_db)
):
    """获取产检项目模板"""
    query = db.query(CheckupTemplate)
    
    if category:
        query = query.filter(CheckupTemplate.category == category)
    if common_only:
        query = query.filter(CheckupTemplate.is_common == True)
    
    templates = query.order_by(CheckupTemplate.sort_order).all()
    return templates


# ==========================================
# Baby Kick Count Endpoints
# ==========================================
@router.post("/baby-kick", response_model=BabyKickCountResponse, status_code=status.HTTP_201_CREATED)
async def create_baby_kick_count(
    kick_data: BabyKickCountCreate,
    db: Session = Depends(get_db)
):
    """创建胎动计数"""
    pregnancy = get_pregnancy_or_404(db, kick_data.pregnancy_id)
    
    end_time = kick_data.end_time or datetime.now()
    
    kick_count = BabyKickCount(
        pregnancy_id=pregnancy.id,
        kick_count=kick_data.kick_count,
        duration_minutes=kick_data.duration_minutes,
        session_type=kick_data.session_type,
        start_time=kick_data.start_time,
        end_time=end_time,
        notes=kick_data.notes
    )
    db.add(kick_count)
    db.commit()
    db.refresh(kick_count)
    
    return kick_count


@router.get("/baby-kick", response_model=List[BabyKickCountResponse])
async def list_baby_kick_counts(
    pregnancy_id: str = Query(..., description="孕产 ID"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    db: Session = Depends(get_db)
):
    """获取胎动记录"""
    get_pregnancy_or_404(db, pregnancy_id)
    
    query = db.query(BabyKickCount).filter(BabyKickCount.pregnancy_id == pregnancy_id)
    
    if start_date:
        query = query.filter(func.date(BabyKickCount.start_time) >= start_date)
    if end_date:
        query = query.filter(func.date(BabyKickCount.start_time) <= end_date)
    
    counts = query.order_by(desc(BabyKickCount.start_time)).all()
    return counts


@router.get("/baby-kick/stats", response_model=BabyKickStatsResponse)
async def get_baby_kick_stats(
    pregnancy_id: str = Query(..., description="孕产 ID"),
    db: Session = Depends(get_db)
):
    """获取胎动统计"""
    pregnancy = get_pregnancy_or_404(db, pregnancy_id)
    
    # 获取所有胎动记录
    counts = db.query(BabyKickCount).filter(
        BabyKickCount.pregnancy_id == pregnancy_id
    ).all()
    
    if not counts:
        return BabyKickStatsResponse(
            total_sessions=0,
            total_kicks=0,
            average_kicks_per_hour=0,
            average_daily_kicks=0,
            last_24h_kicks=0,
            last_7d_average=0,
            trend="stable"
        )
    
    total_kicks = sum(c.kick_count for c in counts)
    total_hours = sum(c.duration_minutes / 60 for c in counts)
    avg_kicks_per_hour = total_kicks / total_hours if total_hours > 0 else 0
    
    # 最近 24 小时
    now = datetime.now()
    yesterday = now - timedelta(days=1)
    last_24h = [c for c in counts if c.start_time >= yesterday]
    last_24h_kicks = sum(c.kick_count for c in last_24h)
    
    # 最近 7 天平均
    last_7d = [c for c in counts if c.start_time >= (now - timedelta(days=7))]
    last_7d_avg = sum(c.kick_count for c in last_7d) / 7 if last_7d else 0
    
    # 计算趋势
    if len(counts) >= 2:
        recent = counts[:3]
        older = counts[3:6] if len(counts) > 3 else counts[-3:]
        recent_avg = sum(c.kick_count for c in recent) / len(recent)
        older_avg = sum(c.kick_count for c in older) / len(older)
        
        if recent_avg > older_avg * 1.2:
            trend = "increasing"
        elif recent_avg < older_avg * 0.8:
            trend = "decreasing"
        else:
            trend = "stable"
    else:
        trend = "stable"
    
    # 异常提醒
    warning = None
    if pregnancy.current_week >= 28:  # 28 周后需要密切关注
        if last_24h_kicks < 10:
            warning = "胎动过少，建议立即就医"
        elif last_24h_kicks > 50:
            warning = "胎动过于频繁，建议咨询医生"
    
    return BabyKickStatsResponse(
        total_sessions=len(counts),
        total_kicks=total_kicks,
        average_kicks_per_hour=round(avg_kicks_per_hour, 1),
        average_daily_kicks=round(last_7d_avg, 1),
        last_24h_kicks=last_24h_kicks,
        last_7d_average=round(last_7d_avg, 1),
        trend=trend,
        warning=warning
    )


# ==========================================
# Contraction Record Endpoints
# ==========================================
@router.post("/contraction", response_model=ContractionRecordResponse, status_code=status.HTTP_201_CREATED)
async def create_contraction_record(
    contraction_data: ContractionRecordCreate,
    db: Session = Depends(get_db)
):
    """创建宫缩记录"""
    pregnancy = get_pregnancy_or_404(db, contraction_data.pregnancy_id)
    
    # 如果是新的宫缩，计算与上次宫缩的间隔
    interval_seconds = None
    if contraction_data.is_active:
        last_contraction = db.query(ContractionRecord).filter(
            ContractionRecord.pregnancy_id == pregnancy_id,
            ContractionRecord.id != contraction_data
        ).order_by(desc(ContractionRecord.start_time)).first()
        
        if last_contraction:
            interval_seconds = int((contraction_data.start_time - last_contraction.start_time).total_seconds())
    
    contraction = ContractionRecord(
        pregnancy_id=pregnancy.id,
        start_time=contraction_data.start_time,
        end_time=contraction_data.end_time,
        duration_seconds=contraction_data.duration_seconds,
        intensity=contraction_data.intensity,
        interval_seconds=interval_seconds or contraction_data.interval_seconds,
        notes=contraction_data.notes,
        is_active=contraction_data.is_active
    )
    db.add(contraction)
    db.commit()
    db.refresh(contraction)
    
    return contraction


@router.get("/contraction", response_model=List[ContractionRecordResponse])
async def list_contraction_records(
    pregnancy_id: str = Query(..., description="孕产 ID"),
    active_only: bool = Query(False, description="是否只显示进行中的"),
    db: Session = Depends(get_db)
):
    """获取宫缩记录"""
    get_pregnancy_or_404(db, pregnancy_id)
    
    query = db.query(ContractionRecord).filter(
        ContractionRecord.pregnancy_id == pregnancy_id
    )
    
    if active_only:
        query = query.filter(ContractionRecord.is_active == True)
    
    contractions = query.order_by(desc(ContractionRecord.start_time)).all()
    return contractions


@router.put("/contraction/{record_id}", response_model=ContractionRecordResponse)
async def update_contraction_record(
    record_id: str,
    update_data: ContractionRecordUpdate,
    db: Session = Depends(get_db)
):
    """更新宫缩记录"""
    record = db.query(ContractionRecord).filter(ContractionRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="宫缩记录不存在")
    
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        setattr(record, field, value)
    
    db.commit()
    db.refresh(record)
    return record


@router.delete("/contraction/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contraction_record(
    record_id: str,
    db: Session = Depends(get_db)
):
    """删除宫缩记录"""
    record = db.query(ContractionRecord).filter(ContractionRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="宫缩记录不存在")
    
    db.delete(record)
    db.commit()
    return None


@router.get("/contraction/stats", response_model=ContractionStatsResponse)
async def get_contraction_stats(
    pregnancy_id: str = Query(..., description="孕产 ID"),
    db: Session = Depends(get_db)
):
    """获取宫缩统计"""
    pregnancy = get_pregnancy_or_404(db, pregnancy_id)
    
    # 获取所有宫缩记录
    contractions = db.query(ContractionRecord).filter(
        ContractionRecord.pregnancy_id == pregnancy_id
    ).all()
    
    if not contractions:
        return ContractionStatsResponse(
            total_contractions=0,
            active_contractions=0,
            average_duration_seconds=0,
            average_interval_seconds=0,
            average_intensity=0,
            regular_pattern=False,
            last_hour_count=0
        )
    
    active = [c for c in contractions if c.is_active]
    completed = [c for c in contractions if c.duration_seconds is not None]
    
    avg_duration = sum(c.duration_seconds for c in completed) / len(completed) if completed else 0
    avg_interval = sum(c.interval_seconds for c in contractions if c.interval_seconds) / len([c for c in contractions if c.interval_seconds]) if any(c.interval_seconds for c in contractions) else 0
    avg_intensity = sum(c.intensity for c in contractions if c.intensity) / len([c for c in contractions if c.intensity]) if any(c.intensity for c in contractions) else 0
    
    # 判断是否有规律 (间隔差异小于 20%)
    intervals = [c.interval_seconds for c in contractions if c.interval_seconds]
    regular_pattern = False
    pattern_description = None
    if len(intervals) >= 3:
        avg_int = sum(intervals) / len(intervals)
        variance = sum(abs(i - avg_int) / avg_int for i in intervals) / len(intervals)
        regular_pattern = variance < 0.2
        
        if regular_pattern and avg_int < 300:  # 5 分钟内
            pattern_description = f"规律宫缩，间隔约{int(avg_int/60)}分钟"
        elif regular_pattern:
            pattern_description = f"规律宫缩，间隔约{int(avg_int/60)}分钟"
        else:
            pattern_description = "不规律宫缩"
    
    # 最近 1 小时
    one_hour_ago = datetime.now() - timedelta(hours=1)
    last_hour = [c for c in contractions if c.start_time >= one_hour_ago]
    
    # 临产预警
    labor_warning = None
    if pregnancy.current_week >= 37:  # 足月
        if regular_pattern and avg_interval < 300 and len(active) > 0:
            labor_warning = "可能即将临产，请准备去医院"
    elif pregnancy.current_week >= 28:
        if len(active) > 5:
            labor_warning = "早产风险，如有不适请立即就医"
    
    return ContractionStatsResponse(
        total_contractions=len(contractions),
        active_contractions=len(active),
        average_duration_seconds=round(avg_duration, 0),
        average_interval_seconds=round(avg_interval, 0),
        average_intensity=round(avg_intensity, 1),
        regular_pattern=regular_pattern,
        labor_warning=labor_warning,
        last_hour_count=len(last_hour),
        pattern_description=pattern_description
    )


# ==========================================
# Combined Health Stats Endpoint
# ==========================================
@router.get("/stats", response_model=HealthStatsResponse)
async def get_health_stats(
    pregnancy_id: str = Query(..., description="孕产 ID"),
    db: Session = Depends(get_db)
):
    """获取综合健康统计数据"""
    pregnancy = get_pregnancy_or_404(db, pregnancy_id)
    
    # 获取下次产检日期
    next_checkup = db.query(CheckupRecord).filter(
        CheckupRecord.pregnancy_id == pregnancy_id,
        CheckupRecord.next_checkup_date != None,
        CheckupRecord.next_checkup_date >= date.today()
    ).order_by(CheckupRecord.next_checkup_date).first()
    
    # 获取上次产检日期
    last_checkup = db.query(CheckupRecord).filter(
        CheckupRecord.pregnancy_id == pregnancy_id
    ).order_by(desc(CheckupRecord.recorded_at)).first()
    
    return HealthStatsResponse(
        upcoming_checkup=next_checkup.next_checkup_date if next_checkup else None,
        last_checkup_date=last_checkup.recorded_at if last_checkup else None
    )
