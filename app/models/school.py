"""School database model."""

from sqlalchemy import Column, Integer, String, Enum as SQLEnum, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.base import Base


class SchoolType(str, enum.Enum):
    """School type enumeration."""
    PRIMARY = "Primary"
    SECONDARY = "Secondary"
    COLLEGE = "College"
    UNIVERSITY = "University"


class School(Base):
    """School model representing a registered school."""
    
    __tablename__ = "schools"
    
    id = Column(Integer, primary_key=True, index=True)
    school_name = Column(String(255), unique=True, nullable=False, index=True)
    school_type = Column(SQLEnum(SchoolType), nullable=False)
    address = Column(String(500), nullable=False)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False)
    estimated_student_count = Column(Integer, nullable=False)
    school_subscription_token = Column(String(255), unique=True, nullable=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Relationship to admin (one-to-one with eager loading)
    admin = relationship(
        "SchoolAdmin",
        back_populates="school",
        uselist=False,
        lazy="joined"  # Eager loading
    )
    
    # Relationship to parents (one-to-many)
    parents = relationship(
        "Parent",
        back_populates="school",
        lazy="select"
    )

