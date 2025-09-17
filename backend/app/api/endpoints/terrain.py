"""
API endpoints for terrain analysis
"""

from fastapi import APIRouter, Query
from typing import Optional
import logging
from datetime import datetime
from app.utils.dem_integration import dem_analytics
from app.schemas.rockfall import ApiResponse

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/terrain/analyze", response_model=ApiResponse)
async def analyze_terrain(
    lat: float = Query(..., description="Latitude of the center point"),
    lon: float = Query(..., description="Longitude of the center point"),
    size: float = Query(1.0, description="Size of the area in degrees"),
    resolution: int = Query(30, description="Resolution in meters")
):
    """
    Analyze terrain for a given location using DEM data
    """
    try:
        # Compute terrain indices
        terrain_data = dem_analytics.compute_terrain_indices(
            lat=lat, lon=lon, size=size, resolution=resolution
        )
        
        if terrain_data:
            return {
                "success": True,
                "data": terrain_data,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "success": False,
                "error": "Failed to analyze terrain",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        logger.error(f"Error analyzing terrain: {str(e)}")
        return {
            "success": False,
            "error": f"Error analyzing terrain: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }