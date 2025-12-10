"""Repository for school and admin database operations."""

from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from typing import Tuple
from datetime import datetime

from app.models.school import School, SchoolType
from app.models.school_admin import SchoolAdmin
from app.exceptions.handlers import DuplicateSchoolNameError, DuplicateAdminEmailError


class SchoolRepository:
    """Repository for school-related database operations."""
    
    @staticmethod
    def check_school_name_exists(db: Session, school_name: str) -> bool:
        """
        Check if a school with the given name already exists.
        
        Args:
            db: Database session
            school_name: School name to check
            
        Returns:
            True if school name exists, False otherwise
        """
        return db.query(School).filter(School.school_name == school_name).first() is not None
    
    @staticmethod
    def check_admin_email_exists(db: Session, admin_email: str) -> bool:
        """
        Check if an admin with the given email already exists.
        
        Args:
            db: Database session
            admin_email: Admin email to check
            
        Returns:
            True if admin email exists, False otherwise
        """
        return db.query(SchoolAdmin).filter(SchoolAdmin.admin_email == admin_email).first() is not None
    
    @staticmethod
    def create_school_with_admin(
        db: Session,
        school_name: str,
        school_type: SchoolType,
        address: str,
        city: str,
        state: str,
        estimated_student_count: int,
        admin_name: str,
        admin_role: str,
        admin_email: str,
        admin_phone: str | None,
        password_hash: str,
        verification_token: str | None = None,
        token_expiration: datetime | None = None,
        subscription_token: str | None = None,
    ) -> Tuple[School, SchoolAdmin]:
        """
        Create a school and its admin in a single transaction.
        Uses eager loading to fetch relationships.
        
        Args:
            db: Database session
            school_name: School name
            school_type: Type of school
            address: School address
            city: City
            state: State
            estimated_student_count: Estimated number of students
            admin_name: Admin full name
            admin_role: Admin role
            admin_email: Admin email
            admin_phone: Admin phone (optional)
            password_hash: Hashed password
            verification_token: Verification token for email verification
            token_expiration: Expiration time for verification token
            
        Returns:
            Tuple of (School, SchoolAdmin) objects with relationships loaded
            
        Raises:
            DuplicateSchoolNameError: If school name already exists
            DuplicateAdminEmailError: If admin email already exists
        """
        # Check for duplicates before creating
        if SchoolRepository.check_school_name_exists(db, school_name):
            raise DuplicateSchoolNameError(f"School name '{school_name}' already exists")
        
        if SchoolRepository.check_admin_email_exists(db, admin_email):
            raise DuplicateAdminEmailError(f"Admin email '{admin_email}' already exists")
        
        # Create school
        school = School(
            school_name=school_name,
            school_type=school_type,
            address=address,
            city=city,
            state=state,
            estimated_student_count=estimated_student_count,
            school_subscription_token=subscription_token,
        )
        
        db.add(school)
        db.flush()  # Flush to get school.id without committing
        
        # Create admin
        admin = SchoolAdmin(
            school_id=school.id,
            admin_name=admin_name,
            admin_role=admin_role,
            admin_email=admin_email,
            admin_phone=admin_phone,
            password_hash=password_hash,
            is_verified=False,
            verification_token=verification_token,
            token_expiration=token_expiration,
        )
        
        db.add(admin)
        
        try:
            db.commit()
            db.refresh(school)
            db.refresh(admin)
            
            # Eager load relationships
            school = db.query(School).options(joinedload(School.admin)).filter(School.id == school.id).first()
            admin = db.query(SchoolAdmin).options(joinedload(SchoolAdmin.school)).filter(SchoolAdmin.id == admin.id).first()
            
            return school, admin
            
        except IntegrityError as e:
            db.rollback()
            # Re-raise as specific exceptions
            error_msg = str(e.orig) if hasattr(e, 'orig') else str(e)
            if "school_name" in error_msg.lower() or "schools_school_name_key" in error_msg:
                raise DuplicateSchoolNameError(f"School name '{school_name}' already exists") from e
            elif "admin_email" in error_msg.lower() or "school_admins_admin_email_key" in error_msg:
                raise DuplicateAdminEmailError(f"Admin email '{admin_email}' already exists") from e
            else:
                raise

