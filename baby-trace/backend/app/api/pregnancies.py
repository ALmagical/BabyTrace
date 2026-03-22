"""
Pregnancy API Routes
"""
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime
from sqlalchemy.orm import Session
from uuid import UUID

from app.db.session import get_db
from app.models.pregnancy import Pregnancy
from app.models.milestone import PregnancyMilestone
from app.schemas.pregnancy import (
    PregnancyCreate,
    PregnancyUpdate,
    PregnancyResponse,
    PregnancyMilestoneResponse,
    PregnancyStageInfo
)
from app.services.pregnancy_service import PregnancyService
from app.services.auth import get_current_user
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=PregnancyResponse, status_code=status.HTTP_201_CREATED)
async def create_pregnancy(
    pregnancy_data: PregnancyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    创建孕期档案
    - 根据末次月经日期自动计算预产期
    - 自动计算当前孕周
    """
    pregnancy = PregnancyService.create_pregnancy(
        db=db,
        user_id=current_user.id,
        last_period_date=pregnancy_data.last_period_date,
        baby_name=pregnancy_data.baby_name
    )
    
    db.commit()
    db.refresh(pregnancy)
    
    # Build response with calculated fields
    current_week, current_day = PregnancyService.calculate_current_week_and_day(
        pregnancy.last_period_date
    )
    stage = PregnancyService.get_pregnancy_stage(current_week)
    days_until_due = PregnancyService.calculate_days_until_due(pregnancy.due_date)
    
    return PregnancyResponse(
        id=str(pregnancy.id),
        user_id=str(pregnancy.user_id),
        due_date=pregnancy.due_date,
        last_period_date=pregnancy.last_period_date,
        current_week=current_week,
        current_day=current_day,
        pregnancy_stage=stage,
        days_until_due=days_until_due,
        status=pregnancy.status,
        baby_name=pregnancy.baby_name,
        created_at=pregnancy.created_at,
        updated_at=pregnancy.updated_at
    )


@router.get("/", response_model=List[PregnancyResponse])
async def list_pregnancies(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取当前用户的所有孕期记录
    """
    pregnancies = db.query(Pregnancy).filter(
        Pregnancy.user_id == current_user.id
    ).order_by(Pregnancy.created_at.desc()).all()
    
    result = []
    for pregnancy in pregnancies:
        # Update week dynamically
        PregnancyService.update_pregnancy_week(db, pregnancy)
        
        current_week, current_day = PregnancyService.calculate_current_week_and_day(
            pregnancy.last_period_date
        )
        stage = PregnancyService.get_pregnancy_stage(current_week)
        days_until_due = PregnancyService.calculate_days_until_due(pregnancy.due_date)
        
        result.append(PregnancyResponse(
            id=str(pregnancy.id),
            user_id=str(pregnancy.user_id),
            due_date=pregnancy.due_date,
            last_period_date=pregnancy.last_period_date,
            current_week=current_week,
            current_day=current_day,
            pregnancy_stage=stage,
            days_until_due=days_until_due,
            status=pregnancy.status,
            baby_name=pregnancy.baby_name,
            created_at=pregnancy.created_at,
            updated_at=pregnancy.updated_at
        ))
    
    return result


@router.get("/{pregnancy_id}", response_model=PregnancyResponse)
async def get_pregnancy(
    pregnancy_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取单个孕期记录详情
    """
    pregnancy = db.query(Pregnancy).filter(
        Pregnancy.id == pregnancy_id,
        Pregnancy.user_id == current_user.id
    ).first()
    
    if not pregnancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孕期记录不存在"
        )
    
    # Update week dynamically
    PregnancyService.update_pregnancy_week(db, pregnancy)
    
    current_week, current_day = PregnancyService.calculate_current_week_and_day(
        pregnancy.last_period_date
    )
    stage = PregnancyService.get_pregnancy_stage(current_week)
    days_until_due = PregnancyService.calculate_days_until_due(pregnancy.due_date)
    
    return PregnancyResponse(
        id=str(pregnancy.id),
        user_id=str(pregnancy.user_id),
        due_date=pregnancy.due_date,
        last_period_date=pregnancy.last_period_date,
        current_week=current_week,
        current_day=current_day,
        pregnancy_stage=stage,
        days_until_due=days_until_due,
        status=pregnancy.status,
        baby_name=pregnancy.baby_name,
        created_at=pregnancy.created_at,
        updated_at=pregnancy.updated_at
    )


@router.put("/{pregnancy_id}", response_model=PregnancyResponse)
async def update_pregnancy(
    pregnancy_id: UUID,
    pregnancy_data: PregnancyUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    更新孕期记录
    """
    pregnancy = db.query(Pregnancy).filter(
        Pregnancy.id == pregnancy_id,
        Pregnancy.user_id == current_user.id
    ).first()
    
    if not pregnancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孕期记录不存在"
        )
    
    update_data = pregnancy_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if value is not None:
            setattr(pregnancy, field, value)
    
    # Update week dynamically
    PregnancyService.update_pregnancy_week(db, pregnancy)
    
    db.commit()
    db.refresh(pregnancy)
    
    current_week, current_day = PregnancyService.calculate_current_week_and_day(
        pregnancy.last_period_date
    )
    stage = PregnancyService.get_pregnancy_stage(current_week)
    days_until_due = PregnancyService.calculate_days_until_due(pregnancy.due_date)
    
    return PregnancyResponse(
        id=str(pregnancy.id),
        user_id=str(pregnancy.user_id),
        due_date=pregnancy.due_date,
        last_period_date=pregnancy.last_period_date,
        current_week=current_week,
        current_day=current_day,
        pregnancy_stage=stage,
        days_until_due=days_until_due,
        status=pregnancy.status,
        baby_name=pregnancy.baby_name,
        created_at=pregnancy.created_at,
        updated_at=pregnancy.updated_at
    )


@router.delete("/{pregnancy_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_pregnancy(
    pregnancy_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    删除孕期记录
    """
    pregnancy = db.query(Pregnancy).filter(
        Pregnancy.id == pregnancy_id,
        Pregnancy.user_id == current_user.id
    ).first()
    
    if not pregnancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孕期记录不存在"
        )
    
    db.delete(pregnancy)
    db.commit()


@router.get("/{pregnancy_id}/milestone", response_model=PregnancyMilestoneResponse)
async def get_pregnancy_milestone(
    pregnancy_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    获取当前孕周的里程碑信息
    """
    pregnancy = db.query(Pregnancy).filter(
        Pregnancy.id == pregnancy_id,
        Pregnancy.user_id == current_user.id
    ).first()
    
    if not pregnancy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="孕期记录不存在"
        )
    
    # Update week dynamically
    PregnancyService.update_pregnancy_week(db, pregnancy)
    current_week = pregnancy.current_week
    
    milestone = PregnancyService.get_milestone(db, current_week)
    
    if not milestone:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="该孕周的里程碑信息暂不可用"
        )
    
    return PregnancyMilestoneResponse(
        week=milestone.week,
        title=milestone.title,
        description=milestone.description,
        baby_size_comparison=milestone.baby_size_comparison,
        baby_length_cm=milestone.baby_length_cm,
        baby_weight_grams=milestone.baby_weight_grams,
        development_highlights=milestone.development_highlights,
        mom_changes=milestone.mom_changes,
        checkup_reminders=milestone.checkup_reminders
    )


@router.get("/milestones/{week}", response_model=PregnancyMilestoneResponse)
async def get_milestone_by_week(
    week: int,
    db: Session = Depends(get_db)
):
    """
    获取指定孕周的里程碑信息
    """
    if week < 1 or week > 40:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="孕周必须在 1-40 之间"
        )
    
    milestone = PregnancyService.get_milestone(db, week)
    
    if not milestone:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="该孕周的里程碑信息暂不可用"
        )
    
    return PregnancyMilestoneResponse(
        week=milestone.week,
        title=milestone.title,
        description=milestone.description,
        baby_size_comparison=milestone.baby_size_comparison,
        baby_length_cm=milestone.baby_length_cm,
        baby_weight_grams=milestone.baby_weight_grams,
        development_highlights=milestone.development_highlights,
        mom_changes=milestone.mom_changes,
        checkup_reminders=milestone.checkup_reminders
    )


@router.get("/stages/{stage}", response_model=PregnancyStageInfo)
async def get_stage_info(stage: str):
    """
    获取孕期阶段信息
    """
    if stage not in ["early", "middle", "late"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="阶段必须是 early, middle 或 late"
        )
    
    stage_name = PregnancyService.get_stage_name(stage)
    stage_desc = PregnancyService.get_stage_description(stage)
    
    week_ranges = {
        "early": "1-12 周",
        "middle": "13-27 周",
        "late": "28-40 周"
    }
    
    return PregnancyStageInfo(
        stage=stage,
        stage_name=stage_name,
        week_range=week_ranges[stage],
        description=stage_desc
    )
