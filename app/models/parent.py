"""Parent database model."""

from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.base import Base


class Parent(Base):
    """Parent model representing a parent subscribed to a school's notifications."""
    
    __tablename__ = "parents"
    
    id = Column(Integer, primary_key=True, index=True)
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=False, index=True)
    parent_name = Column(String(255), nullable=False)
    child_name = Column(String(255), nullable=False)
    child_class = Column(String(100), nullable=False)
    email = Column(String(255), nullable=True)
    device_token = Column(String(500), unique=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    
    # Relationship to school
    school = relationship(
        "School",
        back_populates="parents",
        lazy="select"
    )
    
    # Ensure device_token is unique
    __table_args__ = (
        UniqueConstraint('device_token', name='uq_parents_device_token'),
    )

