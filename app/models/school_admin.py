"""School admin database model."""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class SchoolAdmin(Base):
    """School admin model representing the account owner for a school."""
    
    __tablename__ = "school_admins"
    
    id = Column(Integer, primary_key=True, index=True)
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=False, unique=True)
    admin_name = Column(String(255), nullable=False)
    admin_role = Column(String(100), nullable=False)
    admin_email = Column(String(255), unique=True, nullable=False, index=True)
    admin_phone = Column(String(20), nullable=True)
    password_hash = Column(String(255), nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    verification_token = Column(String(255), unique=True, nullable=True, index=True)
    token_expiration = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationship to school (one-to-one with eager loading)
    school = relationship(
        "School",
        back_populates="admin",
        lazy="joined"  # Eager loading
    )

