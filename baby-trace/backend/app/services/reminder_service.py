"""
Reminder Service
Handles reminder creation, scheduling, and notification delivery
"""
from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import List, Optional, Dict, Any
from datetime import datetime, date, timedelta
from uuid import UUID
import logging

from app.models.reminder import (
    Reminder, ReminderLog, PrenatalCheckupPlan, 
    CheckupPlanTemplate, MedicationTemplate
)
from app.models.pregnancy import Pregnancy
from app.schemas.reminder import ReminderType, RepeatRule, ReminderStatus, CheckupPlanStatus

logger = logging.getLogger(__name__)


class ReminderService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_reminder(
        self,
        user_id: UUID,
        reminder_type: ReminderType,
        title: str,
        scheduled_at: datetime,
        description: Optional[str] = None,
        repeat_rule: Optional[RepeatRule] = None,
        repeat_config: Optional[Dict[str, Any]] = None,
        pregnancy_id: Optional[UUID] = None,
        is_auto_generated: bool = False
    ) -> Reminder:
        """Create a new reminder"""
        reminder = Reminder(
            user_id=user_id,
            pregnancy_id=pregnancy_id,
            reminder_type=reminder_type.value if isinstance(reminder_type, ReminderType) else reminder_type,
            title=title,
            description=description,
            scheduled_at=scheduled_at,
            repeat_rule=repeat_rule.value if isinstance(repeat_rule, RepeatRule) else repeat_rule,
            repeat_config=repeat_config,
            is_auto_generated=is_auto_generated
        )
        
        self.db.add(reminder)
        await self.db.flush()
        
        # Log creation
        await self._log_reminder_action(reminder.id, "created", "system")
        
        await self.db.commit()
        await self.db.refresh(reminder)
        
        logger.info(f"Created reminder {reminder.id} for user {user_id}")
        return reminder
    
    async def get_reminders_by_user(
        self,
        user_id: UUID,
        status: Optional[ReminderStatus] = None,
        reminder_type: Optional[ReminderType] = None,
        pregnancy_id: Optional[UUID] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Reminder]:
        """Get reminders for a user with optional filters"""
        query = select(Reminder).where(Reminder.user_id == user_id)
        
        if status:
            query = query.where(Reminder.status == status.value)
        if reminder_type:
            query = query.where(Reminder.reminder_type == reminder_type.value)
        if pregnancy_id:
            query = query.where(Reminder.pregnancy_id == pregnancy_id)
        if start_date:
            query = query.where(Reminder.scheduled_at >= start_date)
        if end_date:
            query = query.where(Reminder.scheduled_at <= end_date)
        
        query = query.order_by(Reminder.scheduled_at.asc())
        query = query.offset(offset).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_reminder_by_id(self, reminder_id: UUID, user_id: UUID) -> Optional[Reminder]:
        """Get a specific reminder by ID"""
        query = select(Reminder).where(
            and_(
                Reminder.id == reminder_id,
                Reminder.user_id == user_id
            )
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def update_reminder(
        self,
        reminder: Reminder,
        **updates
    ) -> Reminder:
        """Update a reminder"""
        for key, value in updates.items():
            if hasattr(reminder, key) and value is not None:
                if key == 'status':
                    # Handle status transitions
                    old_status = reminder.status
                    reminder.status = value.value if isinstance(value, ReminderStatus) else value
                    
                    # Log status change
                    if old_status != reminder.status:
                        await self._log_reminder_action(reminder.id, f"status_{reminder.status}", "system")
                else:
                    setattr(reminder, key, value)
        
        reminder.updated_at = datetime.now()
        await self.db.commit()
        await self.db.refresh(reminder)
        
        return reminder
    
    async def mark_reminder_read(self, reminder: Reminder) -> Reminder:
        """Mark a reminder as read"""
        reminder.read_at = datetime.now()
        if reminder.status == ReminderStatus.PENDING.value:
            reminder.status = ReminderStatus.READ.value
        
        await self._log_reminder_action(reminder.id, "read", "in_app")
        
        await self.db.commit()
        await self.db.refresh(reminder)
        return reminder
    
    async def mark_reminder_completed(self, reminder: Reminder) -> Reminder:
        """Mark a reminder as completed"""
        reminder.completed_at = datetime.now()
        reminder.status = ReminderStatus.COMPLETED.value
        
        await self._log_reminder_action(reminder.id, "completed", "in_app")
        
        await self.db.commit()
        await self.db.refresh(reminder)
        return reminder
    
    async def mark_reminder_skipped(
        self,
        reminder: Reminder,
        reason: Optional[str] = None
    ) -> Reminder:
        """Mark a reminder as skipped"""
        reminder.skipped_at = datetime.now()
        reminder.skip_reason = reason
        reminder.status = ReminderStatus.SKIPPED.value
        
        await self._log_reminder_action(reminder.id, "skipped", "in_app", metadata={"reason": reason})
        
        await self.db.commit()
        await self.db.refresh(reminder)
        return reminder
    
    async def delete_reminder(self, reminder: Reminder) -> None:
        """Delete a reminder"""
        await self.db.delete(reminder)
        await self.db.commit()
        logger.info(f"Deleted reminder {reminder.id}")
    
    async def _log_reminder_action(
        self,
        reminder_id: UUID,
        action: str,
        channel: Optional[str] = None,
        result: Optional[str] = "success",
        error_message: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ReminderLog:
        """Log a reminder action"""
        log = ReminderLog(
            reminder_id=reminder_id,
            action=action,
            channel=channel,
            result=result,
            error_message=error_message,
            metadata=metadata
        )
        self.db.add(log)
        await self.db.flush()
        return log
    
    async def get_pending_reminders(self, current_time: datetime) -> List[Reminder]:
        """Get all pending reminders that should be sent"""
        query = select(Reminder).where(
            and_(
                Reminder.status == ReminderStatus.PENDING.value,
                Reminder.scheduled_at <= current_time
            )
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def mark_reminder_sent(self, reminder: Reminder, channel: str = "push") -> Reminder:
        """Mark a reminder as sent"""
        reminder.sent_at = datetime.now()
        reminder.status = ReminderStatus.SENT.value
        
        await self._log_reminder_action(reminder.id, "sent", channel)
        
        await self.db.commit()
        await self.db.refresh(reminder)
        return reminder


class PrenatalCheckupService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def generate_checkup_plan(
        self,
        pregnancy_id: UUID,
        due_date: date
    ) -> List[PrenatalCheckupPlan]:
        """Generate a prenatal checkup plan based on due date"""
        # Calculate last period date (assuming 280 days pregnancy)
        last_period_date = due_date - timedelta(days=280)
        current_date = datetime.now().date()
        
        # Get all templates
        query = select(CheckupPlanTemplate).order_by(CheckupPlanTemplate.priority)
        result = await self.db.execute(query)
        templates = list(result.scalars().all())
        
        plans = []
        for template in templates:
            # Calculate recommended date based on gestational week
            gestational_week_start = template.gestational_week_start
            recommended_date = last_period_date + timedelta(weeks=gestational_week_start)
            
            # Determine status based on date
            if recommended_date < current_date:
                status = CheckupPlanStatus.PLANNED.value  # Past due, needs scheduling
            else:
                status = CheckupPlanStatus.PLANNED.value
            
            plan = PrenatalCheckupPlan(
                pregnancy_id=pregnancy_id,
                gestational_week=gestational_week_start,
                checkup_type=template.checkup_type,
                description=template.description,
                recommended_date=recommended_date,
                status=status,
                is_mandatory=template.is_mandatory
            )
            
            plans.append(plan)
            self.db.add(plan)
        
        await self.db.commit()
        
        logger.info(f"Generated {len(plans)} checkup plans for pregnancy {pregnancy_id}")
        return plans
    
    async def get_checkup_plans_by_pregnancy(
        self,
        pregnancy_id: UUID,
        status: Optional[CheckupPlanStatus] = None
    ) -> List[PrenatalCheckupPlan]:
        """Get checkup plans for a pregnancy"""
        query = select(PrenatalCheckupPlan).where(
            PrenatalCheckupPlan.pregnancy_id == pregnancy_id
        )
        
        if status:
            query = query.where(PrenatalCheckupPlan.status == status.value)
        
        query = query.order_by(PrenatalCheckupPlan.gestational_week.asc())
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def update_checkup_plan(
        self,
        plan: PrenatalCheckupPlan,
        **updates
    ) -> PrenatalCheckupPlan:
        """Update a checkup plan"""
        for key, value in updates.items():
            if hasattr(plan, key) and value is not None:
                if key == 'status':
                    plan.status = value.value if isinstance(value, CheckupPlanStatus) else value
                else:
                    setattr(plan, key, value)
        
        plan.updated_at = datetime.now()
        await self.db.commit()
        await self.db.refresh(plan)
        
        return plan
    
    async def get_checkup_templates(self) -> List[CheckupPlanTemplate]:
        """Get all checkup plan templates"""
        query = select(CheckupPlanTemplate).order_by(CheckupPlanTemplate.priority)
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_medication_templates(
        self,
        gestational_week: Optional[int] = None
    ) -> List[MedicationTemplate]:
        """Get medication templates, optionally filtered by gestational week"""
        query = select(MedicationTemplate).where(MedicationTemplate.is_common == True)
        
        if gestational_week is not None:
            query = query.where(
                or_(
                    MedicationTemplate.gestational_week_start == None,
                    MedicationTemplate.gestational_week_start <= gestational_week
                )
            ).where(
                or_(
                    MedicationTemplate.gestational_week_end == None,
                    MedicationTemplate.gestational_week_end >= gestational_week
                )
            )
        
        query = query.order_by(MedicationTemplate.name)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())


class AutoReminderGenerator:
    """Automatically generate reminders based on pregnancy progress"""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.reminder_service = ReminderService(db)
        self.checkup_service = PrenatalCheckupService(db)
    
    async def generate_pregnancy_reminders(
        self,
        user_id: UUID,
        pregnancy: Pregnancy
    ) -> List[Reminder]:
        """Generate all automatic reminders for a pregnancy"""
        reminders = []
        
        # Generate checkup reminders
        checkup_reminders = await self._generate_checkup_reminders(user_id, pregnancy)
        reminders.extend(checkup_reminders)
        
        # Generate medication reminders
        medication_reminders = await self._generate_medication_reminders(user_id, pregnancy)
        reminders.extend(medication_reminders)
        
        # Generate kick count reminders (after 28 weeks)
        if pregnancy.current_week >= 28:
            kick_reminders = await self._generate_kick_count_reminders(user_id, pregnancy)
            reminders.extend(kick_reminders)
        
        logger.info(f"Generated {len(reminders)} automatic reminders for pregnancy {pregnancy.id}")
        return reminders
    
    async def _generate_checkup_reminders(
        self,
        user_id: UUID,
        pregnancy: Pregnancy
    ) -> List[Reminder]:
        """Generate checkup reminders based on checkup plan"""
        reminders = []
        
        plans = await self.checkup_service.get_checkup_plans_by_pregnancy(pregnancy.id)
        
        for plan in plans:
            if plan.recommended_date and plan.status == CheckupPlanStatus.PLANNED.value:
                # Create reminder 1 day before the recommended date
                scheduled_at = datetime.combine(
                    plan.recommended_date - timedelta(days=1),
                    datetime.min.time()
                )
                
                reminder = await self.reminder_service.create_reminder(
                    user_id=user_id,
                    reminder_type=ReminderType.CHECKUP,
                    title=f"产检提醒：{plan.checkup_type}",
                    description=plan.description,
                    scheduled_at=scheduled_at,
                    pregnancy_id=pregnancy.id,
                    is_auto_generated=True
                )
                reminders.append(reminder)
        
        return reminders
    
    async def _generate_medication_reminders(
        self,
        user_id: UUID,
        pregnancy: Pregnancy
    ) -> List[Reminder]:
        """Generate daily medication reminders"""
        reminders = []
        
        medications = await self.checkup_service.get_medication_templates(pregnancy.current_week)
        
        for medication in medications:
            # Create daily reminder at 8:00 AM
            scheduled_at = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
            if scheduled_at < datetime.now():
                scheduled_at += timedelta(days=1)
            
            reminder = await self.reminder_service.create_reminder(
                user_id=user_id,
                reminder_type=ReminderType.MEDICATION,
                title=f"用药提醒：{medication.name}",
                description=f"{medication.description} - 剂量：{medication.dosage}",
                scheduled_at=scheduled_at,
                repeat_rule=RepeatRule.DAILY,
                repeat_config={"time": "08:00"},
                pregnancy_id=pregnancy.id,
                is_auto_generated=True
            )
            reminders.append(reminder)
        
        return reminders
    
    async def _generate_kick_count_reminders(
        self,
        user_id: UUID,
        pregnancy: Pregnancy
    ) -> List[Reminder]:
        """Generate daily kick count reminders (after 28 weeks)"""
        reminders = []
        
        # Create daily reminder at 8:00 PM
        scheduled_at = datetime.now().replace(hour=20, minute=0, second=0, microsecond=0)
        if scheduled_at < datetime.now():
            scheduled_at += timedelta(days=1)
        
        reminder = await self.reminder_service.create_reminder(
            user_id=user_id,
            reminder_type=ReminderType.KICK_COUNT,
            title="胎动计数提醒",
            description="每天固定时间数胎动，建议饭后 1 小时，左侧卧位",
            scheduled_at=scheduled_at,
            repeat_rule=RepeatRule.DAILY,
            repeat_config={"time": "20:00"},
            pregnancy_id=pregnancy.id,
            is_auto_generated=True
        )
        reminders.append(reminder)
        
        return reminders
