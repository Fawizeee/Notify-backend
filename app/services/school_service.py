"""Service layer for school registration business logic."""

from datetime import datetime, timedelta
from sqlalchemy.orm import Session

from app.models.school import SchoolType
from app.schemas.school import SchoolSignupRequest
from app.repositories.school_repository import SchoolRepository
from app.core.security import hash_password, validate_password_strength, generate_verification_token, generate_subscription_token
from app.core.config import settings
from app.services.email_service import EmailService
from app.exceptions.handlers import WeakPasswordError


class SchoolService:
    """Service for school registration operations."""
    
    @staticmethod
    def register_school(db: Session, signup_data: SchoolSignupRequest) -> tuple[dict, int, int]:
        """
        Register a new school with admin account.
        
        Args:
            db: Database session
            signup_data: School signup request data
            
        Returns:
            Tuple of (response_dict, school_id, admin_id)
            
        Raises:
            WeakPasswordError: If password doesn't meet strength requirements
            DuplicateSchoolNameError: If school name already exists
            DuplicateAdminEmailError: If admin email already exists
        """
        # Validate password strength
        is_valid, error_message = validate_password_strength(signup_data.password)
        if not is_valid:
            raise WeakPasswordError(error_message)
        
        # Hash password
        password_hash = hash_password(signup_data.password)
        
        # Convert school_type string to enum
        # Map Pydantic enum value to SQLAlchemy enum
        school_type_enum = SchoolType(signup_data.school_type.value)
        
        # Generate verification token
        verification_token = generate_verification_token()
        token_expiration = datetime.utcnow() + timedelta(minutes=settings.VERIFICATION_TOKEN_EXPIRE_MINUTES)
        
        # Generate subscription token for parent links
        subscription_token = generate_subscription_token()
        
        # Create school and admin via repository with verification token and subscription token
        school, admin = SchoolRepository.create_school_with_admin(
            db=db,
            school_name=signup_data.school_name,
            school_type=school_type_enum,
            address=signup_data.address,
            city=signup_data.city,
            state=signup_data.state,
            estimated_student_count=signup_data.estimated_student_count,
            admin_name=signup_data.admin_name,
            admin_role=signup_data.admin_role.value,
            admin_email=signup_data.admin_email,
            admin_phone=signup_data.admin_phone,
            password_hash=password_hash,
            verification_token=verification_token,
            token_expiration=token_expiration,
            subscription_token=subscription_token,
        )
        
        # Send verification email
        # Build verification link pointing to backend API endpoint
        # Note: FRONTEND_URL should be set to your backend URL (e.g., http://localhost:8000)
        # Or configure it to point to frontend which will handle the route and call backend
        backend_url = settings.FRONTEND_URL.rstrip('/')
        verification_link = f"{backend_url}/api/v1/auth/verify-email?token={verification_token}&email={signup_data.admin_email}"
        EmailService.send_verification_email(
            to_email=signup_data.admin_email,
            admin_name=signup_data.admin_name,
            verification_link=verification_link
        )
        
        # Prepare response
        response_data = {
            "school_id": school.id,
            "admin_id": admin.id,
            "school_name": school.school_name,
            "admin_email": admin.admin_email,
            "message": "School registered successfully. Please check your email to verify your account.",
        }
        
        return response_data, school.id, admin.id

