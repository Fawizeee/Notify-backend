"""add_subscription_token_and_parents_table

Revision ID: 003
Revises: 002
Create Date: 2024-01-03 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add school_subscription_token to schools table
    op.add_column('schools', sa.Column('school_subscription_token', sa.String(length=255), nullable=True))
    
    # Create unique index on school_subscription_token
    op.create_index(op.f('ix_schools_school_subscription_token'), 'schools', ['school_subscription_token'], unique=True)
    
    # Create parents table
    op.create_table(
        'parents',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('school_id', sa.Integer(), nullable=False),
        sa.Column('parent_name', sa.String(length=255), nullable=False),
        sa.Column('child_name', sa.String(length=255), nullable=False),
        sa.Column('child_class', sa.String(length=100), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=True),
        sa.Column('device_token', sa.String(length=500), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['school_id'], ['schools.id'], ),
    )
    
    # Create indexes for parents table
    op.create_index(op.f('ix_parents_id'), 'parents', ['id'], unique=False)
    op.create_index(op.f('ix_parents_school_id'), 'parents', ['school_id'], unique=False)
    op.create_index(op.f('ix_parents_device_token'), 'parents', ['device_token'], unique=True)
    
    # Create unique constraint on device_token
    op.create_unique_constraint('uq_parents_device_token', 'parents', ['device_token'])


def downgrade() -> None:
    # Drop parents table and its constraints/indexes
    op.drop_constraint('uq_parents_device_token', 'parents', type_='unique')
    op.drop_index(op.f('ix_parents_device_token'), table_name='parents')
    op.drop_index(op.f('ix_parents_school_id'), table_name='parents')
    op.drop_index(op.f('ix_parents_id'), table_name='parents')
    op.drop_table('parents')
    
    # Drop school_subscription_token index and column
    op.drop_index(op.f('ix_schools_school_subscription_token'), table_name='schools')
    op.drop_column('schools', 'school_subscription_token')

