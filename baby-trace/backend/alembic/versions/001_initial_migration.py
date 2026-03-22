"""Initial migration - Create all tables

Revision ID: 001_initial
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Enable UUID extension
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    
    # Create users table
    op.create_table('users',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('nickname', sa.String(length=100), nullable=True),
        sa.Column('avatar_url', sa.String(length=500), nullable=True),
        sa.Column('phone', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    
    # Create pregnancies table
    op.create_table('pregnancies',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('due_date', sa.Date(), nullable=False),
        sa.Column('start_date', sa.Date(), nullable=True),
        sa.Column('current_week', sa.Integer(), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=True),
        sa.Column('baby_name', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], )
    )
    op.create_index(op.f('ix_pregnancies_user_id'), 'pregnancies', ['user_id'], unique=False)
    
    # Create weight_logs table
    op.create_table('weight_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pregnancy_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('weight', sa.Float(), nullable=False),
        sa.Column('recorded_at', sa.Date(), nullable=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['pregnancy_id'], ['pregnancies.id'], )
    )
    op.create_index(op.f('ix_weight_logs_pregnancy_id'), 'weight_logs', ['pregnancy_id'], unique=False)
    
    # Create symptom_logs table
    op.create_table('symptom_logs',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pregnancy_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('symptom_type', sa.String(length=50), nullable=False),
        sa.Column('severity', sa.Integer(), nullable=True),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('recorded_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['pregnancy_id'], ['pregnancies.id'], )
    )
    op.create_index(op.f('ix_symptom_logs_pregnancy_id'), 'symptom_logs', ['pregnancy_id'], unique=False)
    
    # Create checkup_records table
    op.create_table('checkup_records',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('pregnancy_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('checkup_type', sa.String(length=100), nullable=True),
        sa.Column('hospital', sa.String(length=200), nullable=True),
        sa.Column('doctor', sa.String(length=100), nullable=True),
        sa.Column('results', sa.Text(), nullable=True),
        sa.Column('report_url', sa.String(length=500), nullable=True),
        sa.Column('recorded_at', sa.Date(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['pregnancy_id'], ['pregnancies.id'], )
    )
    op.create_index(op.f('ix_checkup_records_pregnancy_id'), 'checkup_records', ['pregnancy_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_checkup_records_pregnancy_id'), table_name='checkup_records')
    op.drop_table('checkup_records')
    
    op.drop_index(op.f('ix_symptom_logs_pregnancy_id'), table_name='symptom_logs')
    op.drop_table('symptom_logs')
    
    op.drop_index(op.f('ix_weight_logs_pregnancy_id'), table_name='weight_logs')
    op.drop_table('weight_logs')
    
    op.drop_index(op.f('ix_pregnancies_user_id'), table_name='pregnancies')
    op.drop_table('pregnancies')
    
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_table('users')
    
    op.execute('DROP EXTENSION IF EXISTS "uuid-ossp"')
