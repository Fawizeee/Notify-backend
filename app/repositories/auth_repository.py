"""Repository for authentication-related database operations."""

from sqlalchemy.orm import Session, joinedload
from typing import Optional

from app.models.school_admin import SchoolAdmin


class AuthRepository:
    """Repository for authentication-related database operations."""
    
    @staticmethod
    def get_admin_by_email(db: Session, admin_email: str) -> Optional[SchoolAdmin]:
        """
        Get admin by email with school relationship loaded.
        Uses parameterized query to prevent SQL injection.
        
        Args:
            db: Database session
            admin_email: Admin email address to search for
            
        Returns:
            SchoolAdmin object with school relationship loaded, or None if not found
        """
        # SQLAlchemy ORM automatically uses parameterized queries
        # This prevents SQL injection attacks
        admin = (
            db.query(SchoolAdmin)
            .options(joinedload(SchoolAdmin.school))
            .filter(SchoolAdmin.admin_email == admin_email)
            .first()
        )
        return admin
    
    @staticmethod
    def get_admin_by_id(db: Session, admin_id: int) -> Optional[SchoolAdmin]:
        """
        Get admin by ID with school relationship loaded.
        
        Args:
            db: Database session
            admin_id: Admin ID to search for
            
        Returns:
            SchoolAdmin object with school relationship loaded, or None if not found
        """
        admin = (
            db.query(SchoolAdmin)
            .options(joinedload(SchoolAdmin.school))
            .filter(SchoolAdmin.id == admin_id)
            .first()
        )
        return admin

