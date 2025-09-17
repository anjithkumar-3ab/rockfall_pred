from fastapi import APIRouter
from app.api.endpoints import rockfall, sensor, terrain, alert

router = APIRouter()

# Include all endpoint routers
router.include_router(rockfall.router, tags=["rockfall"])
router.include_router(sensor.router, tags=["sensor"])
router.include_router(terrain.router, tags=["terrain"])
router.include_router(alert.routes.router)