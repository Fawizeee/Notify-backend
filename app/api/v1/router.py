"""API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1.routes import auth, parent

api_router = APIRouter()

# Include route modules
api_router.include_router(auth.router, tags=["Authentication"])
api_router.include_router(parent.router, tags=["Parent Subscription"])

