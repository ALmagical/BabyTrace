"""Add health tracking tables (weight, checkup, baby_kick, contraction)

Revision ID: 003_health_tracking
Revises: 002_pregnancy_milestones
Create Date: 2026-03-21 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from datetime import date

# revision identifiers, used by Alembic.
revision = '003_health_tracking'
down_revision = '002_pregnancy_milestones'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ==========================================
    # 1. Update weight_logs table (enhanced)
    # ==========================================
    op.create_table('weight_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pregnancy_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('weight', sa.Float(), nullable=False),
        sa.Column('unit', sa.String(10), server_default='kg', nullable=False),
        sa.Column('recorded_at', sa.Date(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_weight_logs_pregnancy_id'), 'weight_logs', ['pregnancy_id'], unique=False)
    op.create_index(op.f('ix_weight_logs_recorded_at'), 'weight_logs', ['recorded_at'], unique=False)
    
    # ==========================================
    # 2. Enhance checkup_records table
    # ==========================================
    op.create_table('checkup_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pregnancy_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('checkup_type', sa.String(100), nullable=False),
        sa.Column('hospital', sa.String(200), nullable=True),
        sa.Column('doctor', sa.String(100), nullable=True),
        sa.Column('gestational_week', sa.Integer(), nullable=True),
        sa.Column('baby_heartbeat', sa.Integer(), nullable=True),
        sa.Column('baby_weight_estimate', sa.Integer(), nullable=True),
        sa.Column('fundal_height', sa.Float(), nullable=True),
        sa.Column('blood_pressure', sa.String(20), nullable=True),
        sa.Column('urine_test', sa.Text(), nullable=True),
        sa.Column('blood_test', sa.Text(), nullable=True),
        sa.Column('ultrasound_findings', sa.Text(), nullable=True),
        sa.Column('abnormal_indicators', sa.Text(), nullable=True),
        sa.Column('recommendations', sa.Text(), nullable=True),
        sa.Column('next_checkup_date', sa.Date(), nullable=True),
        sa.Column('report_images', sa.Text(), nullable=True),
        sa.Column('recorded_at', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_checkup_records_pregnancy_id'), 'checkup_records', ['pregnancy_id'], unique=False)
    op.create_index(op.f('ix_checkup_records_recorded_at'), 'checkup_records', ['recorded_at'], unique=False)
    
    # ==========================================
    # 3. Create baby_kick_counts table
    # ==========================================
    op.create_table('baby_kick_counts',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pregnancy_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('kick_count', sa.Integer(), nullable=False),
        sa.Column('duration_minutes', sa.Integer(), nullable=False),
        sa.Column('session_type', sa.String(20), server_default='manual', nullable=False),
        sa.Column('start_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_baby_kick_counts_pregnancy_id'), 'baby_kick_counts', ['pregnancy_id'], unique=False)
    op.create_index(op.f('ix_baby_kick_counts_start_time'), 'baby_kick_counts', ['start_time'], unique=False)
    
    # ==========================================
    # 4. Create contraction_records table
    # ==========================================
    op.create_table('contraction_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pregnancy_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('start_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_time', sa.DateTime(timezone=True), nullable=True),
        sa.Column('duration_seconds', sa.Integer(), nullable=True),
        sa.Column('intensity', sa.Integer(), nullable=True),
        sa.Column('interval_seconds', sa.Integer(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_contraction_records_pregnancy_id'), 'contraction_records', ['pregnancy_id'], unique=False)
    op.create_index(op.f('ix_contraction_records_start_time'), 'contraction_records', ['start_time'], unique=False)
    op.create_index(op.f('ix_contraction_records_is_active'), 'contraction_records', ['is_active'], unique=False)
    
    # ==========================================
    # 5. Create checkup_templates table (pre-defined checkup items)
    # ==========================================
    op.create_table('checkup_templates',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('category', sa.String(50), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('normal_range_min', sa.Float(), nullable=True),
        sa.Column('normal_range_max', sa.Float(), nullable=True),
        sa.Column('unit', sa.String(20), nullable=True),
        sa.Column('is_common', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('sort_order', sa.Integer(), server_default='0', nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Insert common checkup templates
    insert_checkup_templates()


def downgrade() -> None:
    op.drop_table('checkup_templates')
    op.drop_index(op.f('ix_contraction_records_is_active'), table_name='contraction_records')
    op.drop_index(op.f('ix_contraction_records_start_time'), table_name='contraction_records')
    op.drop_index(op.f('ix_contraction_records_pregnancy_id'), table_name='contraction_records')
    op.drop_table('contraction_records')
    op.drop_index(op.f('ix_baby_kick_counts_start_time'), table_name='baby_kick_counts')
    op.drop_index(op.f('ix_baby_kick_counts_pregnancy_id'), table_name='baby_kick_counts')
    op.drop_table('baby_kick_counts')
    op.drop_index(op.f('ix_checkup_records_recorded_at'), table_name='checkup_records')
    op.drop_index(op.f('ix_checkup_records_pregnancy_id'), table_name='checkup_records')
    op.drop_table('checkup_records')
    op.drop_index(op.f('ix_weight_logs_recorded_at'), table_name='weight_logs')
    op.drop_index(op.f('ix_weight_logs_pregnancy_id'), table_name='weight_logs')
    op.drop_table('weight_logs')


def insert_checkup_templates():
    """Insert pre-defined checkup item templates"""
    templates = [
        # Blood test items
        ('血常规 - 血红蛋白', 'blood', 'Hemoglobin，评估贫血情况', 110, 150, 'g/L', True, 1),
        ('血常规 - 红细胞', 'blood', 'Red Blood Cell count', 3.5, 5.0, '10^12/L', True, 2),
        ('血常规 - 白细胞', 'blood', 'White Blood Cell count', 4.0, 10.0, '10^9/L', True, 3),
        ('血常规 - 血小板', 'blood', 'Platelet count', 100, 300, '10^9/L', True, 4),
        ('血糖 - 空腹', 'blood', 'Fasting Blood Glucose', 3.9, 5.1, 'mmol/L', True, 5),
        ('血糖 - 糖耐量 1 小时', 'blood', 'OGTT 1-hour', None, 10.0, 'mmol/L', True, 6),
        ('血糖 - 糖耐量 2 小时', 'blood', 'OGTT 2-hour', None, 8.5, 'mmol/L', True, 7),
        ('血型 - ABO', 'blood', 'ABO 血型', None, None, None, True, 8),
        ('血型 - Rh', 'blood', 'Rh 血型', None, None, None, True, 9),
        ('肝功能 - ALT', 'blood', '丙氨酸氨基转移酶', 0, 40, 'U/L', True, 10),
        ('肝功能 - AST', 'blood', '天门冬氨酸氨基转移酶', 0, 40, 'U/L', True, 11),
        ('肾功能 - 肌酐', 'blood', 'Creatinine', 44, 106, 'umol/L', True, 12),
        ('甲状腺功能 - TSH', 'blood', '促甲状腺激素', 0.1, 2.5, 'mIU/L', True, 13),
        
        # Urine test items
        ('尿常规 - 蛋白', 'urine', 'Urine Protein', None, None, None, True, 20),
        ('尿常规 - 糖', 'urine', 'Urine Glucose', None, None, None, True, 21),
        ('尿常规 - 酮体', 'urine', 'Urine Ketone', None, None, None, True, 22),
        ('尿常规 - 白细胞', 'urine', 'Urine WBC', None, None, None, True, 23),
        
        # Ultrasound items
        ('B 超 - 双顶径 (BPD)', 'ultrasound', 'Biparietal Diameter', None, None, 'mm', True, 30),
        ('B 超 - 头围 (HC)', 'ultrasound', 'Head Circumference', None, None, 'mm', True, 31),
        ('B 超 - 腹围 (AC)', 'ultrasound', 'Abdominal Circumference', None, None, 'mm', True, 32),
        ('B 超 - 股骨长 (FL)', 'ultrasound', 'Femur Length', None, None, 'mm', True, 33),
        ('B 超 - 羊水深度', 'ultrasound', 'Amniotic Fluid Depth', 30, 80, 'mm', True, 34),
        ('B 超 - 胎盘位置', 'ultrasound', 'Placenta Position', None, None, None, True, 35),
        ('B 超 - 胎心率', 'ultrasound', 'Fetal Heart Rate', 110, 160, 'bpm', True, 36),
        
        # Physical exam items
        ('血压 - 收缩压', 'physical', 'Systolic Blood Pressure', 90, 140, 'mmHg', True, 40),
        ('血压 - 舒张压', 'physical', 'Diastolic Blood Pressure', 60, 90, 'mmHg', True, 41),
        ('宫高', 'physical', 'Fundal Height', None, None, 'cm', True, 42),
        ('体重', 'physical', 'Body Weight', None, None, 'kg', True, 43),
    ]
    
    for name, category, desc, min_val, max_val, unit, is_common, sort_order in templates:
        op.execute("""
            INSERT INTO checkup_templates 
            (id, name, category, description, normal_range_min, normal_range_max, unit, is_common, sort_order)
            VALUES (gen_random_uuid(), %s, %s, %s, %s, %s, %s, %s, %s)
        """, (name, category, desc, min_val, max_val, unit, is_common, sort_order))
