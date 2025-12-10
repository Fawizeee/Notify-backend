"""Service layer for email verification business logic."""

from datetime import datetime
from sqlalchemy.orm import Session

from app.repositories.auth_repository import AuthRepository
from app.exceptions.handlers import InvalidCredentialsError


class VerificationService:
    """Service for email verification operations."""
    
    @staticmethod
    def verify_email(db: Session, token: str, email: str) -> dict:
        """
        Verify admin email using token.
        
        Args:
            db: Database session
            token: Verification token
            email: Admin email address
            
        Returns:
            Dictionary with success status and message
            
        Raises:
            InvalidCredentialsError: If token or email is invalid or expired
        """
        # Get admin by email
        admin = AuthRepository.get_admin_by_email(db, email)
        
        if admin is None:
            raise InvalidCredentialsError("Invalid verification link. Admin email not found.")
        
        # Check if already verified
        if admin.is_verified:
            return {
                "success": True,
                "message": "Email already verified. You can log in."
            }
        
        # Check if token matches
        if admin.verification_token != token:
            raise InvalidCredentialsError("Invalid verification token.")
        
        # Check if token is expired
        if admin.token_expiration is None or admin.token_expiration < datetime.utcnow():
            raise InvalidCredentialsError("Verification token has expired. Please request a new verification email.")
        
        # Verify the email
        admin.is_verified = True
        admin.verification_token = None  # Clear token after use (one-time use)
        admin.token_expiration = None
        
        db.commit()
        db.refresh(admin)
        
        return {
            "success": True,
            "message": "Email verified successfully. You can now log in."
        }

