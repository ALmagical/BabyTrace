"""Add reminders and prenatal checkup plan tables

Revision ID: 004_reminders_checkup_plan
Revises: 003_health_tracking
Create Date: 2026-03-21 23:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from datetime import date, timedelta

# revision identifiers, used by Alembic.
revision = '004_reminders_checkup_plan'
down_revision = '003_health_tracking'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ==========================================
    # 1. Create reminders table
    # ==========================================
    op.create_table('reminders',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pregnancy_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('reminder_type', sa.String(20), nullable=False),  # checkup, kick_count, medication, other
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('scheduled_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('repeat_rule', sa.String(20), nullable=True),  # none, daily, weekly, custom
        sa.Column('repeat_config', sa.JSON(), nullable=True),  # Custom repeat configuration
        sa.Column('status', sa.String(20), server_default='pending', nullable=False),  # pending, sent, read
        sa.Column('is_auto_generated', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('sent_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('read_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('skipped_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('skip_reason', sa.String(200), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reminders_user_id'), 'reminders', ['user_id'], unique=False)
    op.create_index(op.f('ix_reminders_pregnancy_id'), 'reminders', ['pregnancy_id'], unique=False)
    op.create_index(op.f('ix_reminders_scheduled_at'), 'reminders', ['scheduled_at'], unique=False)
    op.create_index(op.f('ix_reminders_status'), 'reminders', ['status'], unique=False)
    op.create_index(op.f('ix_reminders_reminder_type'), 'reminders', ['reminder_type'], unique=False)
    
    # ==========================================
    # 2. Create prenatal_checkup_plans table
    # ==========================================
    op.create_table('prenatal_checkup_plans',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pregnancy_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('gestational_week', sa.Integer(), nullable=False),
        sa.Column('checkup_type', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('recommended_date', sa.Date(), nullable=True),
        sa.Column('actual_date', sa.Date(), nullable=True),
        sa.Column('hospital', sa.String(200), nullable=True),
        sa.Column('doctor', sa.String(100), nullable=True),
        sa.Column('appointment_time', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(20), server_default='planned', nullable=False),  # planned, scheduled, completed, skipped
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('checkup_record_id', postgresql.UUID(as_uuid=True), nullable=True),  # Link to actual checkup record
        sa.Column('is_mandatory', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_prenatal_checkup_plans_pregnancy_id'), 'prenatal_checkup_plans', ['pregnancy_id'], unique=False)
    op.create_index(op.f('ix_prenatal_checkup_plans_gestational_week'), 'prenatal_checkup_plans', ['gestational_week'], unique=False)
    op.create_index(op.f('ix_prenatal_checkup_plans_status'), 'prenatal_checkup_plans', ['status'], unique=False)
    
    # ==========================================
    # 3. Create checkup_plan_templates table (standard Chinese prenatal schedule)
    # ==========================================
    op.create_table('checkup_plan_templates',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('gestational_week_start', sa.Integer(), nullable=False),
        sa.Column('gestational_week_end', sa.Integer(), nullable=False),
        sa.Column('checkup_type', sa.String(100), nullable=False),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('preparation_items', sa.Text(), nullable=True),  # JSON array of preparation items
        sa.Column('is_mandatory', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('priority', sa.Integer(), server_default='1', nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Insert standard Chinese prenatal checkup schedule
    insert_checkup_plan_templates()
    
    # ==========================================
    # 4. Create reminder_logs table (for audit trail)
    # ==========================================
    op.create_table('reminder_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('reminder_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('action', sa.String(50), nullable=False),  # created, sent, read, completed, skipped
        sa.Column('channel', sa.String(50), nullable=True),  # push, sms, email, in_app
        sa.Column('result', sa.String(20), nullable=True),  # success, failed
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('metadata', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reminder_logs_reminder_id'), 'reminder_logs', ['reminder_id'], unique=False)
    
    # ==========================================
    # 5. Create medication_templates table (common pregnancy supplements)
    # ==========================================
    op.create_table('medication_templates',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('category', sa.String(50), nullable=False),  # supplement, prescription, vitamin
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('dosage', sa.String(100), nullable=True),
        sa.Column('frequency', sa.String(50), nullable=True),  # daily, twice_daily, weekly
        sa.Column('gestational_week_start', sa.Integer(), nullable=True),
        sa.Column('gestational_week_end', sa.Integer(), nullable=True),
        sa.Column('is_common', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Insert common pregnancy medications/supplements
    insert_medication_templates()


def downgrade() -> None:
    op.drop_table('medication_templates')
    op.drop_table('reminder_logs')
    op.drop_table('checkup_plan_templates')
    op.drop_index(op.f('ix_prenatal_checkup_plans_status'), table_name='prenatal_checkup_plans')
    op.drop_index(op.f('ix_prenatal_checkup_plans_gestational_week'), table_name='prenatal_checkup_plans')
    op.drop_index(op.f('ix_prenatal_checkup_plans_pregnancy_id'), table_name='prenatal_checkup_plans')
    op.drop_table('prenatal_checkup_plans')
    op.drop_index(op.f('ix_reminders_reminder_type'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_status'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_scheduled_at'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_pregnancy_id'), table_name='reminders')
    op.drop_index(op.f('ix_reminders_user_id'), table_name='reminders')
    op.drop_table('reminders')


def insert_checkup_plan_templates():
    """Insert standard Chinese prenatal checkup schedule"""
    templates = [
        # Early pregnancy
        (6, 13, 'initial', '建档检查', '首次产检，建立孕产妇保健手册，全面体检', 
         '["空腹", "带身份证", "带医保卡", "带既往病历"]', True, 1),
        (11, 13, 'nt_scan', 'NT 检查', '胎儿颈后透明层扫描，早期唐氏筛查', 
         '["无需空腹", "提前预约"]', True, 2),
        
        # Mid pregnancy
        (14, 20, 'tangsai', '唐氏筛查', '中期唐氏综合征筛查', 
         '["空腹", "最佳时间 15-20 周"]', True, 3),
        (20, 24, 'anatomy', '大排畸检查', '胎儿系统超声筛查，检查胎儿结构异常', 
         '["无需空腹", "提前预约", "可能需要多次检查"]', True, 4),
        (24, 28, 'ogtt', '糖耐量检查', '妊娠期糖尿病筛查 (OGTT)', 
         '["空腹 8-12 小时", "带葡萄糖粉", "预留 3 小时"]', True, 5),
        
        # Late pregnancy
        (28, 32, 'routine', '常规产检', '常规检查：血压、体重、宫高、腹围、胎心', 
         '["无需空腹"]', False, 6),
        (30, 32, 'ultrasound', 'B 超检查', '胎儿生长发育评估', 
         '["无需空腹"]', False, 7),
        (34, 36, 'routine', '常规产检', '常规检查 + 胎心监护', 
         '["无需空腹", "胎心监护 20 分钟"]', False, 8),
        (36, 37, 'gbstest', 'GBS 检查', 'B 族链球菌筛查', 
         '["无需空腹"]', True, 9),
        (37, 40, 'weekly', '每周产检', '36 周后每周一次产检，胎心监护', 
         '["无需空腹", "带待产包"]', True, 10),
        (38, 39, 'ultrasound', '产前 B 超', '评估胎儿大小、胎位、羊水、胎盘', 
         '["无需空腹"]', False, 11),
        (39, 40, 'assessment', '产前评估', '评估分娩方式，确定预产期', 
         '["无需空腹"]', True, 12),
    ]
    
    for week_start, week_end, checkup_type, title, desc, prep, is_mandatory, priority in templates:
        op.execute("""
            INSERT INTO checkup_plan_templates 
            (id, gestational_week_start, gestational_week_end, checkup_type, title, description, preparation_items, is_mandatory, priority)
            VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, %s, %s, %s)
        """, (week_start, week_end, checkup_type, title, desc, prep, is_mandatory, priority))


def insert_medication_templates():
    """Insert common pregnancy supplements"""
    medications = [
        ('叶酸', 'vitamin', '预防胎儿神经管缺陷', '0.4-0.8mg', 'daily', 0, 12, True),
        ('复合维生素', 'vitamin', '孕期综合营养补充', '1 片', 'daily', 0, 40, True),
        ('钙片', 'supplement', '补充钙质，预防抽筋', '600-1000mg', 'daily', 12, 40, True),
        ('铁剂', 'supplement', '预防和治疗贫血', '根据医嘱', 'daily', 16, 40, False),
        ('DHA', 'supplement', '促进胎儿大脑发育', '200-300mg', 'daily', 12, 40, False),
        ('维生素 D', 'vitamin', '促进钙吸收', '400-800IU', 'daily', 0, 40, False),
        ('益生菌', 'supplement', '改善肠道健康', '根据产品说明', 'daily', 0, 40, False),
    ]
    
    for name, category, desc, dosage, freq, week_start, week_end, is_common in medications:
        op.execute("""
            INSERT INTO medication_templates 
            (id, name, category, description, dosage, frequency, gestational_week_start, gestational_week_end, is_common)
            VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, %s, %s, %s)
        """, (name, category, desc, dosage, freq, week_start, week_end, is_common))
