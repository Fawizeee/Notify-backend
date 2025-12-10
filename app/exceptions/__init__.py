"""Custom exceptions for the application."""

from app.exceptions.handlers import (
    DuplicateSchoolNameError,
    DuplicateAdminEmailError,
    WeakPasswordError,
)

__all__ = [
    "DuplicateSchoolNameError",
    "DuplicateAdminEmailError",
    "WeakPasswordError",
]

