"""create_school_tables

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create enum type for school_type (only if it doesn't exist)
    op.execute("""
        DO $$ BEGIN
            CREATE TYPE schooltype AS ENUM ('Primary', 'Secondary', 'College', 'University');
        EXCEPTION
            WHEN duplicate_object THEN null;
        END $$;
    """)
    
    # Create schools table
    op.create_table(
        'schools',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('school_name', sa.String(length=255), nullable=False),
        sa.Column('school_type', postgresql.ENUM('Primary', 'Secondary', 'College', 'University', name='schooltype', create_type=False), nullable=False),
        sa.Column('address', sa.String(length=500), nullable=False),
        sa.Column('city', sa.String(length=100), nullable=False),
        sa.Column('state', sa.String(length=100), nullable=False),
        sa.Column('estimated_student_count', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for schools table
    op.create_index(op.f('ix_schools_id'), 'schools', ['id'], unique=False)
    op.create_index(op.f('ix_schools_school_name'), 'schools', ['school_name'], unique=True)
    
    # Create school_admins table
    op.create_table(
        'school_admins',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('school_id', sa.Integer(), nullable=False),
        sa.Column('admin_name', sa.String(length=255), nullable=False),
        sa.Column('admin_role', sa.String(length=100), nullable=False),
        sa.Column('admin_email', sa.String(length=255), nullable=False),
        sa.Column('admin_phone', sa.String(length=20), nullable=True),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['school_id'], ['schools.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('school_id')
    )
    
    # Create indexes for school_admins table
    op.create_index(op.f('ix_school_admins_id'), 'school_admins', ['id'], unique=False)
    op.create_index(op.f('ix_school_admins_admin_email'), 'school_admins', ['admin_email'], unique=True)


def downgrade() -> None:
    # Drop indexes
    op.drop_index(op.f('ix_school_admins_admin_email'), table_name='school_admins')
    op.drop_index(op.f('ix_school_admins_id'), table_name='school_admins')
    op.drop_index(op.f('ix_schools_school_name'), table_name='schools')
    op.drop_index(op.f('ix_schools_id'), table_name='schools')
    
    # Drop tables
    op.drop_table('school_admins')
    op.drop_table('schools')
    
    # Drop enum type (only if it exists)
    op.execute("DROP TYPE IF EXISTS schooltype")

