"""Authentication-related Pydantic schemas and enums."""

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, EmailStr, Field


class SchoolTypeEnum(str, Enum):
    """School type enumeration for Pydantic validation."""
    PRIMARY = "Primary"
    SECONDARY = "Secondary"
    COLLEGE = "College"
    UNIVERSITY = "University"


class AdminRoleEnum(str, Enum):
    """Admin role enumeration for Pydantic validation."""
    PRINCIPAL = "Principal"
    ICT_OFFICER = "ICT Officer"
    ADMIN_STAFF = "Admin Staff"


class LoginRequest(BaseModel):
    """Request schema for school admin login."""
    
    admin_email: EmailStr = Field(..., description="Admin email address")
    password: str = Field(..., min_length=1, description="Admin password")
    
    class Config:
        json_schema_extra = {
            "example": {
                "admin_email": "john.doe@springfield.edu",
                "password": "SecurePass123"
            }
        }


class LoginResponse(BaseModel):
    """Response schema for successful login."""
    
    admin_id: int = Field(..., description="ID of the authenticated admin")
    school_id: int = Field(..., description="ID of the school associated with the admin")
    school_name: str = Field(..., description="Name of the school")
    school_type: str = Field(..., description="Type of school")
    state: str = Field(..., description="State where the school is located")
    city: str = Field(..., description="City where the school is located")
    access_token: str = Field(..., description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_at: datetime = Field(..., description="Token expiration timestamp")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "admin_id": 1,
                "school_id": 1,
                "school_name": "Springfield Elementary School",
                "school_type": "Primary",
                "state": "Illinois",
                "city": "Springfield",
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "expires_at": "2024-01-02T12:00:00Z"
            }
        }


class EmailVerificationResponse(BaseModel):
    """Response schema for email verification."""
    
    success: bool = Field(..., description="Whether verification was successful")
    message: str = Field(..., description="Verification result message")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Email verified successfully. You can now log in."
            }
        }
