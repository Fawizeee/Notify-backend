"""Repository for parent-related database operations."""

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import Optional, List

from app.models.parent import Parent
from app.models.school import School
from app.exceptions.handlers import DuplicateDeviceTokenError


class ParentRepository:
    """Repository for parent-related database operations."""
    
    @staticmethod
    def get_school_by_subscription_token(db: Session, subscription_token: str) -> Optional[School]:
        """
        Get school by subscription token.
        
        Args:
            db: Database session
            subscription_token: Subscription token to search for
            
        Returns:
            School object if found, None otherwise
        """
        return db.query(School).filter(School.school_subscription_token == subscription_token).first()
    
    @staticmethod
    def check_device_token_exists(db: Session, device_token: str) -> bool:
        """
        Check if a device token already exists.
        
        Args:
            db: Database session
            device_token: Device token to check
            
        Returns:
            True if device token exists, False otherwise
        """
        return db.query(Parent).filter(Parent.device_token == device_token).first() is not None
    
    @staticmethod
    def create_parent(
        db: Session,
        school_id: int,
        parent_name: str,
        child_name: str,
        child_class: str,
        email: Optional[str],
        device_token: str,
    ) -> Parent:
        """
        Create a new parent record.
        
        Args:
            db: Database session
            school_id: School ID
            parent_name: Parent full name
            child_name: Child name(s)
            child_class: Child class/grade
            email: Parent email (optional)
            device_token: Device token / Push registration token
            
        Returns:
            Created Parent object
            
        Raises:
            DuplicateDeviceTokenError: If device token already exists
        """
        # Check for duplicate device token
        if ParentRepository.check_device_token_exists(db, device_token):
            raise DuplicateDeviceTokenError(f"Device token '{device_token}' is already registered")
        
        parent = Parent(
            school_id=school_id,
            parent_name=parent_name,
            child_name=child_name,
            child_class=child_class,
            email=email,
            device_token=device_token,
        )
        
        db.add(parent)
        
        try:
            db.commit()
            db.refresh(parent)
            return parent
        except IntegrityError as e:
            db.rollback()
            error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
            if "device_token" in error_msg.lower() or "uq_parents_device_token" in error_msg:
                raise DuplicateDeviceTokenError(f"Device token '{device_token}' is already registered") from e
            else:
                raise
    
    @staticmethod
    def get_parents_by_school_id(db: Session, school_id: int) -> List[Parent]:
        """
        Get all parents for a school.
        
        Args:
            db: Database session
            school_id: School ID
            
        Returns:
            List of Parent objects
        """
        return db.query(Parent).filter(Parent.school_id == school_id).order_by(Parent.created_at.desc()).all()

