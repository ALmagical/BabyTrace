"""
Pregnancy Service - Business Logic
"""
from datetime import date, timedelta
from typing import Optional, Tuple
from sqlalchemy.orm import Session

from app.models.pregnancy import Pregnancy
from app.models.milestone import PregnancyMilestone


class PregnancyService:
    """Service for pregnancy-related calculations and operations"""
    
    @staticmethod
    def calculate_due_date(last_period_date: date) -> date:
        """
        Calculate due date using Naegele's rule
        预产期 = 末次月经 + 280 天 (40 周)
        """
        return last_period_date + timedelta(days=280)
    
    @staticmethod
    def calculate_current_week_and_day(last_period_date: date, reference_date: Optional[date] = None) -> Tuple[int, int]:
        """
        Calculate current pregnancy week and day
        Returns: (week, day) where week is 1-40 and day is 0-6
        """
        if reference_date is None:
            reference_date = date.today()
        
        days_elapsed = (reference_date - last_period_date).days
        
        if days_elapsed < 0:
            return 0, 0
        
        # Calculate week and day
        week = min(days_elapsed // 7 + 1, 40)
        day = days_elapsed % 7
        
        return week, day
    
    @staticmethod
    def get_pregnancy_stage(week: int) -> str:
        """
        Get pregnancy stage based on week
        - Early: 1-12 weeks (孕早期)
        - Middle: 13-27 weeks (孕中期)
        - Late: 28-40 weeks (孕晚期)
        """
        if week <= 12:
            return "early"
        elif week <= 27:
            return "middle"
        else:
            return "late"
    
    @staticmethod
    def get_stage_name(stage: str) -> str:
        """Get Chinese name for pregnancy stage"""
        stage_names = {
            "early": "孕早期",
            "middle": "孕中期",
            "late": "孕晚期"
        }
        return stage_names.get(stage, "未知")
    
    @staticmethod
    def get_stage_description(stage: str) -> str:
        """Get description for pregnancy stage"""
        descriptions = {
            "early": "胎儿器官形成关键期，需要注意休息，补充叶酸，避免剧烈运动",
            "middle": "相对舒适的时期，胎儿稳定增长，适合进行适度运动和胎教",
            "late": "胎儿快速生长，准备分娩，需要定期产检，注意胎动"
        }
        return descriptions.get(stage, "")
    
    @staticmethod
    def calculate_days_until_due(due_date: date, reference_date: Optional[date] = None) -> int:
        """Calculate days remaining until due date"""
        if reference_date is None:
            reference_date = date.today()
        
        return (due_date - reference_date).days
    
    @staticmethod
    def get_milestone(db: Session, week: int) -> Optional[PregnancyMilestone]:
        """Get milestone for a specific week"""
        week = min(max(week, 1), 40)  # Clamp to 1-40
        return db.query(PregnancyMilestone).filter(
            PregnancyMilestone.week == week
        ).first()
    
    @staticmethod
    def create_pregnancy(
        db: Session,
        user_id: str,
        last_period_date: date,
        baby_name: Optional[str] = None
    ) -> Pregnancy:
        """Create a new pregnancy record"""
        due_date = PregnancyService.calculate_due_date(last_period_date)
        current_week, _ = PregnancyService.calculate_current_week_and_day(last_period_date)
        
        pregnancy = Pregnancy(
            user_id=user_id,
            due_date=due_date,
            last_period_date=last_period_date,
            current_week=current_week,
            baby_name=baby_name,
            status="active"
        )
        
        db.add(pregnancy)
        return pregnancy
    
    @staticmethod
    def update_pregnancy_week(db: Session, pregnancy: Pregnancy) -> None:
        """Update pregnancy week based on last_period_date"""
        if pregnancy.last_period_date:
            new_week, _ = PregnancyService.calculate_current_week_and_day(
                pregnancy.last_period_date
            )
            pregnancy.current_week = new_week
