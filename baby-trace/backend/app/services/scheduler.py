"""
APScheduler Service
Handles scheduled tasks for reminders and notifications
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
import logging
from typing import Optional

from app.db.session import async_session_factory
from app.services.reminder_service import ReminderService, AutoReminderGenerator
from app.models.pregnancy import Pregnancy
from sqlalchemy import select

logger = logging.getLogger(__name__)


class SchedulerService:
    _instance: Optional['SchedulerService'] = None
    _scheduler: Optional[AsyncIOScheduler] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._scheduler is None:
            self._scheduler = AsyncIOScheduler()
    
    def start(self):
        """Start the scheduler"""
        if self._scheduler and not self._scheduler.running:
            self._scheduler.start()
            logger.info("Scheduler started")
    
    def shutdown(self, wait=True):
        """Shutdown the scheduler"""
        if self._scheduler and self._scheduler.running:
            self._scheduler.shutdown(wait=wait)
            logger.info("Scheduler shutdown complete")
    
    def add_reminder_check_job(self):
        """Add job to check and send pending reminders every minute"""
        self._scheduler.add_job(
            self._check_and_send_reminders,
            IntervalTrigger(minutes=1),
            id='check_reminders',
            name='Check and send pending reminders',
            replace_existing=True
        )
        logger.info("Added reminder check job")
    
    def add_daily_reminder_generation_job(self):
        """Add job to generate daily reminders at 2 AM"""
        self._scheduler.add_job(
            self._generate_daily_reminders,
            CronTrigger(hour=2, minute=0),
            id='generate_daily_reminders',
            name='Generate daily reminders',
            replace_existing=True
        )
        logger.info("Added daily reminder generation job")
    
    async def _check_and_send_reminders(self):
        """Check for pending reminders and send them"""
        try:
            logger.info("Checking for pending reminders...")
            
            async with async_session_factory() as db:
                service = ReminderService(db)
                current_time = datetime.now()
                
                # Get pending reminders
                pending_reminders = await service.get_pending_reminders(current_time)
                
                logger.info(f"Found {len(pending_reminders)} pending reminders")
                
                for reminder in pending_reminders:
                    try:
                        # Send notification (placeholder for actual push notification)
                        await self._send_notification(reminder)
                        
                        # Mark as sent
                        await service.mark_reminder_sent(reminder, channel="push")
                        
                        logger.info(f"Sent reminder {reminder.id} to user {reminder.user_id}")
                    except Exception as e:
                        logger.error(f"Failed to send reminder {reminder.id}: {str(e)}")
                        # Log the error
                        await service._log_reminder_action(
                            reminder.id,
                            "send_failed",
                            "push",
                            result="failed",
                            error_message=str(e)
                        )
        
        except Exception as e:
            logger.error(f"Error in reminder check job: {str(e)}")
    
    async def _send_notification(self, reminder):
        """
        Send push notification for a reminder
        This is a placeholder - integrate with actual push service (e.g., Alibaba Cloud Push)
        """
        # TODO: Integrate with actual push notification service
        # For now, just log the notification
        notification_payload = {
            "reminder_id": str(reminder.id),
            "user_id": str(reminder.user_id),
            "title": reminder.title,
            "body": reminder.description or "",
            "type": reminder.reminder_type,
            "scheduled_at": reminder.scheduled_at.isoformat()
        }
        
        logger.info(f"Would send push notification: {notification_payload}")
        
        # Future integration example:
        # from app.services.push_service import PushService
        # push_service = PushService()
        # await push_service.send_notification(
        #     user_id=reminder.user_id,
        #     title=reminder.title,
        #     body=reminder.description,
        #     data={"reminder_id": str(reminder.id), "type": "reminder"}
        # )
    
    async def _generate_daily_reminders(self):
        """Generate automatic reminders for all active pregnancies"""
        try:
            logger.info("Generating daily automatic reminders...")
            
            async with async_session_factory() as db:
                # Get all active pregnancies
                query = select(Pregnancy).where(Pregnancy.status == "active")
                result = await db.execute(query)
                pregnancies = list(result.scalars().all())
                
                logger.info(f"Found {len(pregnancies)} active pregnancies")
                
                for pregnancy in pregnancies:
                    try:
                        generator = AutoReminderGenerator(db)
                        await generator.generate_pregnancy_reminders(
                            pregnancy.user_id,
                            pregnancy
                        )
                        logger.info(f"Generated reminders for pregnancy {pregnancy.id}")
                    except Exception as e:
                        logger.error(f"Failed to generate reminders for pregnancy {pregnancy.id}: {str(e)}")
        
        except Exception as e:
            logger.error(f"Error in daily reminder generation job: {str(e)}")
    
    def add_job(self, func, trigger, job_id: str, **kwargs):
        """Add a custom job to the scheduler"""
        self._scheduler.add_job(func, trigger, id=job_id, replace_existing=True, **kwargs)
        logger.info(f"Added job {job_id}")
    
    def remove_job(self, job_id: str):
        """Remove a job from the scheduler"""
        self._scheduler.remove_job(job_id)
        logger.info(f"Removed job {job_id}")
    
    def get_job(self, job_id: str):
        """Get a job by ID"""
        return self._scheduler.get_job(job_id)


# Global scheduler instance
scheduler = SchedulerService()


def init_scheduler():
    """Initialize and start the scheduler"""
    scheduler.start()
    scheduler.add_reminder_check_job()
    scheduler.add_daily_reminder_generation_job()
    logger.info("Scheduler initialized with default jobs")


def shutdown_scheduler():
    """Shutdown the scheduler"""
    scheduler.shutdown()
