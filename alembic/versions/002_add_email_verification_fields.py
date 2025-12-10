"""add_email_verification_fields

Revision ID: 002
Revises: 001
Create Date: 2024-01-02 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Add email verification fields to school_admins table
    op.add_column('school_admins', sa.Column('is_verified', sa.Boolean(), nullable=False, server_default='false'))
    op.add_column('school_admins', sa.Column('verification_token', sa.String(length=255), nullable=True))
    op.add_column('school_admins', sa.Column('token_expiration', sa.DateTime(timezone=True), nullable=True))
    
    # Create unique index on verification_token
    op.create_index(op.f('ix_school_admins_verification_token'), 'school_admins', ['verification_token'], unique=True)


def downgrade() -> None:
    # Drop index
    op.drop_index(op.f('ix_school_admins_verification_token'), table_name='school_admins')
    
    # Drop columns
    op.drop_column('school_admins', 'token_expiration')
    op.drop_column('school_admins', 'verification_token')
    op.drop_column('school_admins', 'is_verified')

