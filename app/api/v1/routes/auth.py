"""Authentication routes including school signup and login."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.school import SchoolSignupRequest, SchoolSignupResponse
from app.schemas.auth import LoginRequest, LoginResponse, EmailVerificationResponse
from app.services.school_service import SchoolService
from app.services.auth_service import AuthService
from app.services.verification_service import VerificationService
from app.exceptions.handlers import (
    DuplicateSchoolNameError,
    DuplicateAdminEmailError,
    WeakPasswordError,
    InvalidCredentialsError,
    AccountDisabledError,
    EmailNotVerifiedError,
)

router = APIRouter()


@router.post(
    "/auth/school/signup",
    response_model=SchoolSignupResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new school",
    description="Register a new school with admin account. School name and admin email must be unique.",
    tags=["Authentication"],
)
async def school_signup(
    signup_data: SchoolSignupRequest,
    db: Session = Depends(get_db),
) -> SchoolSignupResponse:
    """
    Register a new school with admin account.
    
    This endpoint:
    - Validates all required fields
    - Checks for duplicate school names and admin emails
    - Validates password strength
    - Hashes the password before storing
    - Creates school and admin records in a transaction
    
    Args:
        signup_data: School signup request data
        db: Database session (dependency injection)
        
    Returns:
        SchoolSignupResponse with school_id, admin_id, and success message
        
    Raises:
        HTTPException 400: Validation errors (missing fields, invalid format, weak password)
        HTTPException 409: Duplicate school name or admin email
        HTTPException 500: Internal server error
    """
    try:
        response_data, school_id, admin_id = SchoolService.register_school(db, signup_data)
        return SchoolSignupResponse(**response_data)
        
    except WeakPasswordError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except DuplicateSchoolNameError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A school with this name already exists: {str(e)}"
        )
    
    except DuplicateAdminEmailError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An admin with this email already exists: {str(e)}"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during school registration: {str(e)}"
        )


@router.post(
    "/auth/school/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    summary="Login school admin",
    description="Authenticate a school admin and receive a JWT access token.",
    tags=["Authentication"],
)
async def school_login(
    login_data: LoginRequest,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """
    Authenticate a school admin.
    
    This endpoint:
    - Validates admin email format
    - Verifies admin email exists in database
    - Validates password against stored hash
    - Returns admin info, school info, and JWT token
    
    Args:
        login_data: Login request data (admin_email, password)
        db: Database session (dependency injection)
        
    Returns:
        LoginResponse with admin_id, school_id, school info, and JWT token
        
    Raises:
        HTTPException 401: Invalid credentials (wrong email or password)
        HTTPException 403: Account disabled or deleted
        HTTPException 500: Internal server error
    """
    try:
        return AuthService.login_admin(db, login_data)
        
    except InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    
    except EmailNotVerifiedError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    
    except AccountDisabledError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during login: {str(e)}"
        )


@router.get(
    "/auth/verify-email",
    response_model=EmailVerificationResponse,
    status_code=status.HTTP_200_OK,
    summary="Verify admin email",
    description="Verify admin email address using verification token sent via email.",
    tags=["Authentication"],
)
async def verify_email(
    token: str,
    email: str,
    db: Session = Depends(get_db),
) -> EmailVerificationResponse:
    """
    Verify admin email address.
    
    This endpoint:
    - Validates the verification token
    - Checks if token matches the admin email
    - Verifies token hasn't expired
    - Marks admin email as verified
    - Clears the verification token (one-time use)
    
    Args:
        token: Verification token from email link
        email: Admin email address
        db: Database session (dependency injection)
        
    Returns:
        EmailVerificationResponse with success status and message
        
    Raises:
        HTTPException 400: Invalid token or email
        HTTPException 500: Internal server error
    """
    try:
        result = VerificationService.verify_email(db, token, email)
        return EmailVerificationResponse(**result)
        
    except InvalidCredentialsError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during email verification: {str(e)}"
        )

