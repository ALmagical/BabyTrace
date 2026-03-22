# Phase 4 Quick Reference Guide

## 🚀 Quick Start

### Backend Setup

```bash
# Install new dependency
cd /home/admin/.openclaw/workspace/baby-trace/backend
pip install apscheduler==3.10.4

# Run migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
# Install new dependency
cd /home/admin/.openclaw/workspace/baby-trace/frontend
flutter pub get

# Run app
flutter run
```

---

## 📡 API Endpoints

### Reminders

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/reminders` | Create reminder |
| GET | `/api/v1/reminders` | List reminders |
| GET | `/api/v1/reminders/{id}` | Get reminder |
| PUT | `/api/v1/reminders/{id}` | Update reminder |
| DELETE | `/api/v1/reminders/{id}` | Delete reminder |
| POST | `/api/v1/reminders/{id}/mark-read` | Mark as read |
| POST | `/api/v1/reminders/{id}/complete` | Mark as completed |
| POST | `/api/v1/reminders/{id}/skip` | Mark as skipped |
| POST | `/api/v1/reminders/auto-generate` | Auto-generate |
| POST | `/api/v1/reminders/checkup-plans/generate` | Generate plan |
| GET | `/api/v1/reminders/checkup-plans` | List plans |
| PUT | `/api/v1/reminders/checkup-plans/{id}` | Update plan |
| GET | `/api/v1/reminders/templates/checkup` | Get templates |
| GET | `/api/v1/reminders/templates/medication` | Get medications |

### Example Requests

**Create Reminder:**
```bash
curl -X POST http://localhost:8000/api/v1/reminders \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "reminder_type": "checkup",
    "title": "产检提醒",
    "scheduled_at": "2026-03-22T10:00:00",
    "description": "记得空腹",
    "pregnancy_id": "uuid-here"
  }'
```

**Auto-Generate Reminders:**
```bash
curl -X POST http://localhost:8000/api/v1/reminders/auto-generate \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "pregnancy_id": "uuid-here",
    "generate_checkup": true,
    "generate_medication": true,
    "generate_kick_count": true
  }'
```

**Generate Checkup Plan:**
```bash
curl -X POST http://localhost:8000/api/v1/reminders/checkup-plans/generate \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "pregnancy_id": "uuid-here",
    "due_date": "2026-10-01"
  }'
```

---

## 📱 Flutter Routes

| Route | Screen | Parameters |
|-------|--------|------------|
| `/reminders` | RemindersScreen | - |
| `/reminders/create` | CreateReminderScreen | `?pregnancy_id=xxx` |
| `/pregnancy/:pregnancyId/checkup-plan` | CheckupPlanScreen | `pregnancyId` (path) |

### Navigation Examples

```dart
// Navigate to reminders list
context.push('/reminders');

// Create reminder for pregnancy
context.push('/reminders/create?pregnancy_id=$pregnancyId');

// View checkup plan
context.push('/pregnancy/$pregnancyId/checkup-plan');
```

---

## 💾 Database Tables

### reminders
```sql
CREATE TABLE reminders (
    id UUID PRIMARY KEY,
    user_id UUID NOT NULL,
    pregnancy_id UUID,
    reminder_type VARCHAR(20) NOT NULL,  -- checkup, kick_count, medication, other
    title VARCHAR(200) NOT NULL,
    description TEXT,
    scheduled_at TIMESTAMP NOT NULL,
    repeat_rule VARCHAR(20),  -- none, daily, weekly, custom
    repeat_config JSONB,
    status VARCHAR(20) DEFAULT 'pending',  -- pending, sent, read, completed, skipped
    is_auto_generated BOOLEAN DEFAULT false,
    sent_at TIMESTAMP,
    read_at TIMESTAMP,
    completed_at TIMESTAMP,
    skipped_at TIMESTAMP,
    skip_reason VARCHAR(200)
);
```

### prenatal_checkup_plans
```sql
CREATE TABLE prenatal_checkup_plans (
    id UUID PRIMARY KEY,
    pregnancy_id UUID NOT NULL,
    gestational_week INTEGER NOT NULL,
    checkup_type VARCHAR(100) NOT NULL,
    description TEXT,
    recommended_date DATE,
    actual_date DATE,
    appointment_time TIMESTAMP,
    hospital VARCHAR(200),
    doctor VARCHAR(100),
    status VARCHAR(20) DEFAULT 'planned',  -- planned, scheduled, completed, skipped
    notes TEXT,
    checkup_record_id UUID,
    is_mandatory BOOLEAN DEFAULT true
);
```

---

## 🔄 Reminder Status Flow

```
pending → sent → read → completed
                      ↘ skipped
```

### Status Transitions

| From | To | Method |
|------|----|--------|
| pending | sent | Scheduler (auto) |
| sent | read | User opens notification |
| pending | completed | `POST /complete` |
| pending | skipped | `POST /skip` |
| read | completed | `POST /complete` |
| read | skipped | `POST /skip` |

---

## ⏰ Scheduler Jobs

### Job 1: Check Reminders
- **Schedule:** Every minute
- **Function:** `_check_and_send_reminders()`
- **Logic:**
  1. Query pending reminders where `scheduled_at <= now`
  2. Send push notification (placeholder)
  3. Mark as sent
  4. Log action

### Job 2: Generate Daily Reminders
- **Schedule:** Daily at 2:00 AM
- **Function:** `_generate_daily_reminders()`
- **Logic:**
  1. Get all active pregnancies
  2. For each pregnancy, generate:
     - Medication reminders (daily at 8:00 AM)
     - Kick count reminders (daily at 8:00 PM, if >= 28 weeks)

---

## 🏥 Standard Checkup Schedule (China)

| Week Range | Type | Title | Mandatory |
|------------|------|-------|-----------|
| 6-13 | initial | 建档检查 | ✅ |
| 11-13 | nt_scan | NT 检查 | ✅ |
| 14-20 | tangsai | 唐氏筛查 | ✅ |
| 20-24 | anatomy | 大排畸检查 | ✅ |
| 24-28 | ogtt | 糖耐量检查 | ✅ |
| 28-32 | routine | 常规产检 | ❌ |
| 30-32 | ultrasound | B 超检查 | ❌ |
| 34-36 | routine | 常规产检 | ❌ |
| 36-37 | gbstest | GBS 检查 | ✅ |
| 37-40 | weekly | 每周产检 | ✅ |
| 38-39 | ultrasound | 产前 B 超 | ❌ |
| 39-40 | assessment | 产前评估 | ✅ |

---

## 💊 Common Medications

| Name | Category | Dosage | Frequency | Weeks |
|------|----------|--------|-----------|-------|
| 叶酸 | vitamin | 0.4-0.8mg | daily | 0-12 |
| 复合维生素 | vitamin | 1 片 | daily | 0-40 |
| 钙片 | supplement | 600-1000mg | daily | 12-40 |
| 铁剂 | supplement | 根据医嘱 | daily | 16-40 |
| DHA | supplement | 200-300mg | daily | 12-40 |
| 维生素 D | vitamin | 400-800IU | daily | 0-40 |
| 益生菌 | supplement | 根据产品 | daily | 0-40 |

---

## 🛠️ Common Tasks

### Manually Trigger Reminder Check

```python
from app.services.scheduler import scheduler
await scheduler._check_and_send_reminders()
```

### Generate Reminders for Specific Pregnancy

```python
from app.services.reminder_service import AutoReminderGenerator
from app.models.pregnancy import Pregnancy

pregnancy = await db.get(Pregnancy, pregnancy_id)
generator = AutoReminderGenerator(db)
reminders = await generator.generate_pregnancy_reminders(
    user_id=pregnancy.user_id,
    pregnancy=pregnancy
)
```

### Send Test Notification

```python
from app.services.notification_service import NotificationService

service = NotificationService()
await service.showReminder(
    id=12345,
    title="Test Reminder",
    body="This is a test",
    channelId="reminders"
)
```

---

## 🐛 Debugging

### Check Scheduler Status

```python
from app.services.scheduler import scheduler

# Get all jobs
jobs = scheduler._scheduler.get_jobs()
for job in jobs:
    print(f"Job: {job.id}, Next run: {job.next_run_time}")
```

### Query Pending Reminders

```sql
SELECT id, user_id, title, scheduled_at, status
FROM reminders
WHERE status = 'pending'
  AND scheduled_at <= NOW()
ORDER BY scheduled_at;
```

### Check Reminder Logs

```sql
SELECT r.title, rl.action, rl.channel, rl.result, rl.created_at
FROM reminder_logs rl
JOIN reminders r ON rl.reminder_id = r.id
WHERE r.user_id = 'USER_UUID'
ORDER BY rl.created_at DESC
LIMIT 20;
```

---

## 📊 Monitoring Queries

### Reminders by Status

```sql
SELECT status, COUNT(*) as count
FROM reminders
WHERE user_id = 'USER_UUID'
GROUP BY status;
```

### Checkup Plan Progress

```sql
SELECT 
    status,
    COUNT(*) as count,
    COUNT(*) * 100.0 / SUM(COUNT(*)) OVER() as percentage
FROM prenatal_checkup_plans
WHERE pregnancy_id = 'PREGNANCY_UUID'
GROUP BY status;
```

### Auto vs Manual Reminders

```sql
SELECT 
    is_auto_generated,
    COUNT(*) as count
FROM reminders
WHERE user_id = 'USER_UUID'
GROUP BY is_auto_generated;
```

---

## 🔧 Configuration

### Environment Variables (Backend)

```bash
# Scheduler
SCHEDULER_ENABLED=true
SCHEDULER_TIMEZONE=Asia/Shanghai

# Push Notifications (Aliyun)
ALIYUN_ACCESS_KEY=your_access_key
ALIYUN_SECRET_KEY=your_secret_key
ALIYUN_PUSH_APP_KEY=your_app_key
```

### Notification Settings (Flutter)

```dart
// Android notification channels
const reminderChannel = AndroidNotificationChannel(
  'reminders',
  'Reminders',
  importance: Importance.high,
);

// iOS notification settings
const iosSettings = DarwinInitializationSettings(
  requestAlertPermission: true,
  requestBadgePermission: true,
  requestSoundPermission: true,
);
```

---

## 📚 Code Locations

### Backend

| Component | File |
|-----------|------|
| Models | `backend/app/models/reminder.py` |
| Schemas | `backend/app/schemas/reminder.py` |
| Services | `backend/app/services/reminder_service.py` |
| Scheduler | `backend/app/services/scheduler.py` |
| API Routes | `backend/app/api/reminders.py` |
| Migration | `backend/alembic/versions/004_add_reminders_and_checkup_plan.py` |

### Frontend

| Component | File |
|-----------|------|
| Models | `frontend/lib/models/reminder.dart` |
| Models | `frontend/lib/models/checkup_plan.dart` |
| Services | `frontend/lib/services/reminder_service.dart` |
| Services | `frontend/lib/services/notification_service.dart` |
| Screens | `frontend/lib/screens/reminders/` |
| Routes | `frontend/lib/config/routes.dart` |

---

## 🎯 Testing Checklist

### Backend
- [ ] Run migrations successfully
- [ ] Create reminder via API
- [ ] List reminders with filters
- [ ] Update reminder status
- [ ] Delete reminder
- [ ] Auto-generate reminders
- [ ] Generate checkup plan
- [ ] Scheduler starts on app startup
- [ ] Scheduler jobs run on schedule

### Frontend
- [ ] View reminders list
- [ ] Create new reminder
- [ ] Mark reminder as completed
- [ ] Skip reminder
- [ ] Delete reminder
- [ ] Filter reminders
- [ ] View checkup plan
- [ ] Schedule appointment
- [ ] Receive local notification
- [ ] Tap notification to navigate

---

## 🆘 Troubleshooting

### Scheduler Not Starting

**Symptom:** No "Scheduler initialized" log message

**Solution:**
1. Check `main.py` has `init_scheduler()` in startup event
2. Verify `apscheduler` is installed: `pip list | grep apscheduler`
3. Check for import errors in `scheduler.py`

### Reminders Not Sending

**Symptom:** Reminders stay in `pending` status

**Solution:**
1. Check scheduler logs for errors
2. Verify job is running: `scheduler._scheduler.get_job('check_reminders')`
3. Check database query returns pending reminders
4. Verify system time matches expected schedule

### Notifications Not Showing (Flutter)

**Symptom:** No notification appears

**Solution:**
1. Check permissions: `NotificationService().requestPermissions()`
2. Verify channel is created (Android)
3. Check notification is scheduled: `getPendingNotifications()`
4. Test with immediate notification (no schedule)

### Checkup Plan Not Generating

**Symptom:** Empty checkup plan list

**Solution:**
1. Verify pregnancy_id is correct
2. Check due_date is valid
3. Verify templates exist in database
4. Check migration ran: `SELECT COUNT(*) FROM checkup_plan_templates`

---

**Last Updated:** 2026-03-21  
**Version:** 1.0
