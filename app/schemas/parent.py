"""Pydantic schemas for parent subscription operations."""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class ParentSubscriptionRequest(BaseModel):
    """Request schema for parent subscription."""
    
    parent_name: str = Field(..., min_length=1, max_length=255, description="Parent full name")
    child_name: str = Field(..., min_length=1, max_length=255, description="Child name(s)")
    child_class: str = Field(..., min_length=1, max_length=100, description="Child class/grade")
    email: Optional[EmailStr] = Field(None, description="Parent email (optional)")
    device_token: str = Field(..., min_length=1, max_length=500, description="Device token / Push registration token")
    
    class Config:
        json_schema_extra = {
            "example": {
                "parent_name": "John Doe",
                "child_name": "Jane Doe",
                "child_class": "Grade 5A",
                "email": "john.doe@example.com",
                "device_token": "fcm_token_abc123xyz789"
            }
        }


class ParentSubscriptionResponse(BaseModel):
    """Response schema for parent subscription."""
    
    parent_id: int
    school_id: int
    parent_name: str
    child_name: str
    child_class: str
    email: Optional[str]
    message: str
    created_at: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "parent_id": 1,
                "school_id": 1,
                "parent_name": "John Doe",
                "child_name": "Jane Doe",
                "child_class": "Grade 5A",
                "email": "john.doe@example.com",
                "message": "Parent subscription successful",
                "created_at": "2024-01-15T10:30:00Z"
            }
        }


class ParentInfo(BaseModel):
    """Parent information for list responses."""
    
    parent_id: int
    parent_name: str
    child_name: str
    child_class: str
    email: Optional[str]
    device_token: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ParentListResponse(BaseModel):
    """Response schema for listing parents."""
    
    school_id: int
    school_name: str
    total_parents: int
    parents: list[ParentInfo]
    
    class Config:
        json_schema_extra = {
            "example": {
                "school_id": 1,
                "school_name": "Springfield Elementary School",
                "total_parents": 2,
                "parents": [
                    {
                        "parent_id": 1,
                        "parent_name": "John Doe",
                        "child_name": "Jane Doe",
                        "child_class": "Grade 5A",
                        "email": "john.doe@example.com",
                        "device_token": "fcm_token_abc123xyz789",
                        "created_at": "2024-01-15T10:30:00Z"
                    }
                ]
            }
        }

