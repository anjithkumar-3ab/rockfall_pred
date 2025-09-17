"""
Alert API endpoints
"""

from fastapi import APIRouter
from app.api.endpoints.alert import acknowledgment, analytics

router = APIRouter(prefix="/alert", tags=["alerts"])

# Include all alert endpoint routers
router.include_router(acknowledgment.router)
router.include_router(analytics.router)