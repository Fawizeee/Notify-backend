"""Service layer for parent subscription business logic."""

from sqlalchemy.orm import Session

from app.schemas.parent import ParentSubscriptionRequest, ParentSubscriptionResponse, ParentListResponse, ParentInfo
from app.repositories.parent_repository import ParentRepository
from app.repositories.school_repository import SchoolRepository
from app.exceptions.handlers import InvalidSubscriptionTokenError, DuplicateDeviceTokenError


class ParentService:
    """Service for parent subscription operations."""
    
    @staticmethod
    def subscribe_parent(
        db: Session,
        subscription_token: str,
        subscription_data: ParentSubscriptionRequest
    ) -> ParentSubscriptionResponse:
        """
        Subscribe a parent to a school's notifications.
        
        Args:
            db: Database session
            subscription_token: School subscription token
            subscription_data: Parent subscription request data
            
        Returns:
            ParentSubscriptionResponse with parent info and success message
            
        Raises:
            InvalidSubscriptionTokenError: If subscription token is invalid
            DuplicateDeviceTokenError: If device token already exists
        """
        # Validate subscription token and get school
        school = ParentRepository.get_school_by_subscription_token(db, subscription_token)
        
        if school is None:
            raise InvalidSubscriptionTokenError("Invalid or expired subscription token")
        
        # Create parent record
        parent = ParentRepository.create_parent(
            db=db,
            school_id=school.id,
            parent_name=subscription_data.parent_name,
            child_name=subscription_data.child_name,
            child_class=subscription_data.child_class,
            email=subscription_data.email,
            device_token=subscription_data.device_token,
        )
        
        return ParentSubscriptionResponse(
            parent_id=parent.id,
            school_id=parent.school_id,
            parent_name=parent.parent_name,
            child_name=parent.child_name,
            child_class=parent.child_class,
            email=parent.email,
            message="Parent subscription successful",
            created_at=parent.created_at,
        )
    
    @staticmethod
    def get_parents_by_school(
        db: Session,
        school_id: int
    ) -> ParentListResponse:
        """
        Get all parents subscribed to a school.
        
        Args:
            db: Database session
            school_id: School ID
            
        Returns:
            ParentListResponse with school info and list of parents
        """
        # Get school to verify it exists and get school name
        from app.models.school import School
        school = db.query(School).filter(School.id == school_id).first()
        if school is None:
            raise ValueError(f"School with ID {school_id} not found")
        
        # Get parents
        parents = ParentRepository.get_parents_by_school_id(db, school_id)
        
        # Convert to ParentInfo schemas
        parent_infos = [
            ParentInfo(
                parent_id=parent.id,
                parent_name=parent.parent_name,
                child_name=parent.child_name,
                child_class=parent.child_class,
                email=parent.email,
                device_token=parent.device_token,
                created_at=parent.created_at,
            )
            for parent in parents
        ]
        
        return ParentListResponse(
            school_id=school_id,
            school_name=school.school_name,
            total_parents=len(parent_infos),
            parents=parent_infos,
        )

