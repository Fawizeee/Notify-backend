"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1.router import api_router
from app.exceptions.handlers import (
    DuplicateSchoolNameError,
    DuplicateAdminEmailError,
    WeakPasswordError,
    EmailNotVerifiedError,
    InvalidSubscriptionTokenError,
    DuplicateDeviceTokenError,
    duplicate_school_name_handler,
    duplicate_admin_email_handler,
    weak_password_handler,
    email_not_verified_handler,
    invalid_subscription_token_handler,
    duplicate_device_token_handler,
)
from sqlalchemy.exc import IntegrityError
from app.exceptions.handlers import integrity_error_handler

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="WebNotify Backend API for school notification system",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Register exception handlers
app.add_exception_handler(DuplicateSchoolNameError, duplicate_school_name_handler)
app.add_exception_handler(DuplicateAdminEmailError, duplicate_admin_email_handler)
app.add_exception_handler(WeakPasswordError, weak_password_handler)
app.add_exception_handler(EmailNotVerifiedError, email_not_verified_handler)
app.add_exception_handler(InvalidSubscriptionTokenError, invalid_subscription_token_handler)
app.add_exception_handler(DuplicateDeviceTokenError, duplicate_device_token_handler)
app.add_exception_handler(IntegrityError, integrity_error_handler)


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "WebNotify Backend API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

