"""Parent subscription routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.parent import ParentSubscriptionRequest, ParentSubscriptionResponse, ParentListResponse
from app.services.parent_service import ParentService
from app.core.dependencies import get_current_admin
from app.models.school_admin import SchoolAdmin
from app.exceptions.handlers import (
    InvalidSubscriptionTokenError,
    DuplicateDeviceTokenError,
)

router = APIRouter()


@router.get(
    "/subscribe/{school_subscription_token}",
    status_code=status.HTTP_200_OK,
    summary="Get parent subscription form",
    description="Serve parent registration form (frontend endpoint). Returns form configuration.",
    tags=["Parent Subscription"],
)
async def get_subscription_form(
    school_subscription_token: str,
    db: Session = Depends(get_db),
):
    """
    Get parent subscription form information.
    
    This endpoint validates the subscription token and returns school information
    for displaying the subscription form to parents.
    
    Args:
        school_subscription_token: School subscription token from URL
        db: Database session (dependency injection)
        
    Returns:
        JSON with school information and form configuration
        
    Raises:
        HTTPException 400: Invalid subscription token
    """
    from app.repositories.parent_repository import ParentRepository
    
    school = ParentRepository.get_school_by_subscription_token(db, school_subscription_token)
    
    if school is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired subscription token"
        )
    
    return {
        "school_id": school.id,
        "school_name": school.school_name,
        "school_type": school.school_type.value,
        "message": "Subscription form ready"
    }


@router.post(
    "/subscribe/{school_subscription_token}",
    response_model=ParentSubscriptionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Subscribe parent to school notifications",
    description="Submit parent information, validate token, and save parent/device info.",
    tags=["Parent Subscription"],
)
async def subscribe_parent(
    school_subscription_token: str,
    subscription_data: ParentSubscriptionRequest,
    db: Session = Depends(get_db),
) -> ParentSubscriptionResponse:
    """
    Subscribe a parent to a school's notifications.
    
    This endpoint:
    - Validates the subscription token
    - Ensures device token is unique
    - Links parent/device to the correct school_id using the token
    - Creates parent record in database
    
    Args:
        school_subscription_token: School subscription token from URL
        subscription_data: Parent subscription request data
        db: Database session (dependency injection)
        
    Returns:
        ParentSubscriptionResponse with parent info and success message
        
    Raises:
        HTTPException 400: Invalid subscription token or validation errors
        HTTPException 409: Duplicate device token
        HTTPException 500: Internal server error
    """
    try:
        return ParentService.subscribe_parent(db, school_subscription_token, subscription_data)
        
    except InvalidSubscriptionTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except DuplicateDeviceTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during parent subscription: {str(e)}"
        )


@router.get(
    "/parents/{school_id}",
    response_model=ParentListResponse,
    status_code=status.HTTP_200_OK,
    summary="List parents for a school (admin only)",
    description="Get all parents/devices subscribed to a school. Requires admin JWT authentication.",
    tags=["Parent Subscription"],
)
async def list_parents(
    school_id: int,
    current_admin: SchoolAdmin = Depends(get_current_admin),
    db: Session = Depends(get_db),
) -> ParentListResponse:
    """
    List all parents subscribed to a school.
    
    This endpoint:
    - Requires admin JWT authentication
    - Verifies admin belongs to the requested school
    - Returns list of all parents with their device tokens
    
    Args:
        school_id: School ID to list parents for
        current_admin: Authenticated admin (from JWT token)
        db: Database session (dependency injection)
        
    Returns:
        ParentListResponse with school info and list of parents
        
    Raises:
        HTTPException 403: Admin doesn't belong to requested school
        HTTPException 404: School not found
        HTTPException 500: Internal server error
    """
    # Verify admin belongs to the requested school
    if current_admin.school_id != school_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access parents for your own school"
        )
    
    try:
        return ParentService.get_parents_by_school(db, school_id)
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred while fetching parents: {str(e)}"
        )

