"""Custom exception classes and FastAPI exception handlers."""

from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError


class DuplicateSchoolNameError(Exception):
    """Raised when attempting to register a school with an existing name."""
    pass


class DuplicateAdminEmailError(Exception):
    """Raised when attempting to register an admin with an existing email."""
    pass


class WeakPasswordError(Exception):
    """Raised when password does not meet strength requirements."""
    pass


class InvalidCredentialsError(Exception):
    """Raised when login credentials are invalid (wrong email or password)."""
    pass


class AccountDisabledError(Exception):
    """Raised when attempting to login to a disabled or deleted account."""
    pass


class EmailNotVerifiedError(Exception):
    """Raised when attempting to login with an unverified email."""
    pass


class InvalidSubscriptionTokenError(Exception):
    """Raised when subscription token is invalid or expired."""
    pass


class DuplicateDeviceTokenError(Exception):
    """Raised when attempting to register a device token that already exists."""
    pass


async def duplicate_school_name_handler(request: Request, exc: DuplicateSchoolNameError) -> JSONResponse:
    """Handle duplicate school name errors."""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "DuplicateSchoolNameError",
            "message": "A school with this name already exists",
            "detail": str(exc)
        }
    )


async def duplicate_admin_email_handler(request: Request, exc: DuplicateAdminEmailError) -> JSONResponse:
    """Handle duplicate admin email errors."""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "DuplicateAdminEmailError",
            "message": "An admin with this email already exists",
            "detail": str(exc)
        }
    )


async def weak_password_handler(request: Request, exc: WeakPasswordError) -> JSONResponse:
    """Handle weak password errors."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "WeakPasswordError",
            "message": "Password does not meet strength requirements",
            "detail": str(exc)
        }
    )


async def email_not_verified_handler(request: Request, exc: EmailNotVerifiedError) -> JSONResponse:
    """Handle email not verified errors."""
    return JSONResponse(
        status_code=status.HTTP_401_UNAUTHORIZED,
        content={
            "error": "EmailNotVerifiedError",
            "message": "Email not verified. Please check your inbox.",
            "detail": str(exc)
        }
    )


async def invalid_subscription_token_handler(request: Request, exc: InvalidSubscriptionTokenError) -> JSONResponse:
    """Handle invalid subscription token errors."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "InvalidSubscriptionTokenError",
            "message": "Invalid or expired subscription token",
            "detail": str(exc)
        }
    )


async def duplicate_device_token_handler(request: Request, exc: DuplicateDeviceTokenError) -> JSONResponse:
    """Handle duplicate device token errors."""
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "DuplicateDeviceTokenError",
            "message": "Device token is already registered",
            "detail": str(exc)
        }
    )


async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    """Handle SQLAlchemy integrity errors (unique constraints, foreign keys, etc.)."""
    error_message = str(exc.orig) if hasattr(exc, 'orig') else str(exc)
    
    # Check for specific constraint violations
    if "school_name" in error_message.lower() or "schools_school_name_key" in error_message:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "error": "DuplicateSchoolNameError",
                "message": "A school with this name already exists",
                "detail": "School name must be unique"
            }
        )
    
    if "admin_email" in error_message.lower() or "school_admins_admin_email_key" in error_message:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "error": "DuplicateAdminEmailError",
                "message": "An admin with this email already exists",
                "detail": "Admin email must be unique"
            }
        )
    
    if "device_token" in error_message.lower() or "uq_parents_device_token" in error_message:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={
                "error": "DuplicateDeviceTokenError",
                "message": "Device token is already registered",
                "detail": "Device token must be unique"
            }
        )
    
    # Generic integrity error
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={
            "error": "IntegrityError",
            "message": "Database constraint violation",
            "detail": error_message
        }
    )

