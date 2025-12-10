"""Pydantic schemas for request/response validation."""

from app.schemas.school import SchoolSignupRequest, SchoolSignupResponse
from app.schemas.auth import SchoolTypeEnum, AdminRoleEnum

__all__ = [
    "SchoolSignupRequest",
    "SchoolSignupResponse",
    "SchoolTypeEnum",
    "AdminRoleEnum",
]

