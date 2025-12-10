"""Pydantic schemas for school-related operations."""

from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional

from app.schemas.auth import SchoolTypeEnum, AdminRoleEnum


class SchoolSignupRequest(BaseModel):
    """Request schema for school signup."""
    
    # School Information
    school_name: str = Field(..., min_length=1, max_length=255, description="School name (must be unique)")
    school_type: SchoolTypeEnum = Field(..., description="Type of school")
    address: str = Field(..., min_length=1, max_length=500, description="School address")
    city: str = Field(..., min_length=1, max_length=100, description="City")
    state: str = Field(..., min_length=1, max_length=100, description="State")
    
    # Admin Information
    admin_name: str = Field(..., min_length=1, max_length=255, description="Admin full name")
    admin_role: AdminRoleEnum = Field(..., description="Admin role")
    admin_email: EmailStr = Field(..., description="Admin email (must be unique)")
    admin_phone: Optional[str] = Field(None, max_length=20, description="Admin phone number (optional)")
    
    # Account Security
    password: str = Field(..., min_length=8, description="Account password")
    
    # Push Notification Setup
    estimated_student_count: int = Field(..., gt=0, description="Estimated number of students")
    
    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength."""
        import re
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not re.search(r'[a-zA-Z]', v):
            raise ValueError("Password must contain at least one letter")
        if not re.search(r'[0-9]', v):
            raise ValueError("Password must contain at least one number")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "school_name": "Springfield Elementary School",
                "school_type": "Primary",
                "address": "123 Education Street",
                "city": "Springfield",
                "state": "Illinois",
                "admin_name": "John Doe",
                "admin_role": "Principal",
                "admin_email": "john.doe@springfield.edu",
                "admin_phone": "+1234567890",
                "password": "SecurePass123",
                "estimated_student_count": 500
            }
        }


class SchoolSignupResponse(BaseModel):
    """Response schema for school signup."""
    
    school_id: int = Field(..., description="ID of the created school")
    admin_id: int = Field(..., description="ID of the created admin")
    school_name: str = Field(..., description="School name")
    admin_email: EmailStr = Field(..., description="Admin email")
    message: str = Field(default="School registered successfully. Please check your email to verify your account.", description="Success message")
    
    class Config:
        from_attributes = True

