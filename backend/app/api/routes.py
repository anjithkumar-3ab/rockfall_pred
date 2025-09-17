from fastapi import APIRouter
from app.api.endpoints import rockfall

router = APIRouter()

# Include all endpoint routers
router.include_router(rockfall.router, tags=["rockfall"])

# Add more routers here as needed