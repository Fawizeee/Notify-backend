"""Service layer for authentication business logic."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.schemas.auth import LoginRequest, LoginResponse
from app.repositories.auth_repository import AuthRepository
from app.core.security import verify_password, create_access_token
from app.core.config import settings
from app.exceptions.handlers import InvalidCredentialsError, AccountDisabledError, EmailNotVerifiedError


class AuthService:
    """Service for authentication operations."""
    
    @staticmethod
    def login_admin(db: Session, login_data: LoginRequest) -> LoginResponse:
        """
        Authenticate a school admin and return login response with JWT token.
        
        Args:
            db: Database session
            login_data: Login request data containing email and password
            
        Returns:
            LoginResponse with admin info, school info, and JWT token
            
        Raises:
            InvalidCredentialsError: If email doesn't exist or password is incorrect
            AccountDisabledError: If account is disabled or deleted (future use)
        """
        # Query admin by email with school relationship
        # Uses parameterized query via SQLAlchemy ORM
        admin = AuthRepository.get_admin_by_email(db, login_data.admin_email)
        
        # Verify admin email exists
        if admin is None:
            raise InvalidCredentialsError("Invalid email or password")
        
        # Check if email is verified
        if not admin.is_verified:
            raise EmailNotVerifiedError("Email not verified. Please check your inbox.")
        
        # Note: For future use, check if account is disabled or deleted
        # if admin.is_disabled or admin.deleted_at:
        #     raise AccountDisabledError("Account is disabled or deleted")
        
        # Validate password
        if not verify_password(login_data.password, admin.password_hash):
            raise InvalidCredentialsError("Invalid email or password")
        
        # Ensure school relationship is loaded
        if admin.school is None:
            raise InvalidCredentialsError("School information not found for this admin")
        
        # Create JWT token with admin_id and school_id
        token_data = {
            "admin_id": admin.id,
            "school_id": admin.school_id,
        }
        
        # Calculate expiration time
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(data=token_data, expires_delta=expires_delta)
        expires_at = datetime.utcnow() + expires_delta
        
        # Build response
        return LoginResponse(
            admin_id=admin.id,
            school_id=admin.school_id,
            school_name=admin.school.school_name,
            school_type=admin.school.school_type.value,  # Convert enum to string
            state=admin.school.state,
            city=admin.school.city,
            access_token=access_token,
            token_type="bearer",
            expires_at=expires_at,
        )

