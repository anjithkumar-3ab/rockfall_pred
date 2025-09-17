from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
from datetime import datetime

from app.schemas.rockfall import (
    RockfallInputParams, 
    ApiResponse, 
    HistoricalData
)
from app.models.ensemble_model import EnsembleModel

# Create shared model instance
ensemble_model = EnsembleModel()

# Create router
router = APIRouter()

@router.post("/predict", response_model=ApiResponse)
async def predict_rockfall(params: RockfallInputParams):
    """
    Submit rockfall parameters and get prediction
    """
    try:
        prediction = ensemble_model.predict(params.dict())
        return {
            "success": True,
            "data": prediction,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@router.get("/predictions/{prediction_id}", response_model=ApiResponse)
async def get_prediction_by_id(prediction_id: str):
    """
    Get a specific prediction by ID
    """
    prediction = ensemble_model.get_prediction_by_id(prediction_id)
    
    if not prediction:
        return {
            "success": False,
            "error": f"Prediction with ID {prediction_id} not found",
            "timestamp": datetime.now().isoformat()
        }
    
    return {
        "success": True,
        "data": prediction,
        "timestamp": datetime.now().isoformat()
    }

@router.get("/historical", response_model=ApiResponse)
async def get_historical_data(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0)
):
    """
    Get historical prediction data with pagination
    """
    try:
        historical_data = ensemble_model.get_historical_data(limit, offset)
        return {
            "success": True,
            "data": historical_data,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

@router.get("/monitoring", response_model=ApiResponse)
async def get_monitoring_data(
    startDate: str,
    endDate: str,
    parameters: Optional[str] = None
):
    """
    Get monitoring data for a specific time period
    This is a mock implementation that would be replaced with real sensor data
    """
    try:
        # Parse parameters if provided
        param_list = parameters.split(',') if parameters else []
        
        # Generate mock monitoring data
        monitoring_data = generate_mock_monitoring_data(startDate, endDate, param_list)
        
        return {
            "success": True,
            "data": {"monitoringData": monitoring_data},
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "timestamp": datetime.now().isoformat()
        }

# Helper function for monitoring data
def generate_mock_monitoring_data(start_date: str, end_date: str, parameters: List[str] = []):
    """Generate mock monitoring data"""
    import random
    from datetime import datetime, timedelta
    
    result = []
    start = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
    end = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
    
    # Default parameters if none specified
    params_to_monitor = parameters if parameters else [
        "rainfallIntensity", "seismicActivity", "temperatureVariation"
    ]
    
    # Generate a data point for each day
    current = start
    while current <= end:
        for param in params_to_monitor:
            # Skip boolean parameters
            if param not in ["blastingActivity", "excavationNearby"]:
                value = generate_parameter_value(param)
                
                result.append({
                    "timestamp": current.isoformat(),
                    "parameter": param,
                    "value": value,
                    "locationId": "MAIN-01"  # Mock location ID
                })
        
        # Move to next day
        current += timedelta(days=1)
    
    return result

def generate_parameter_value(parameter: str):
    """Generate realistic mock values for different parameters"""
    import random
    
    if parameter == "rainfallIntensity":
        return round(random.random() * 100, 2)  # 0-100 mm/day
    elif parameter == "seismicActivity":
        return round(random.random() * 0.5, 3)  # 0-0.5 g
    elif parameter == "temperatureVariation":
        return round(random.random() * 20, 1)  # 0-20 degrees C
    elif parameter == "slopeAngle":
        return round(60 + random.random() * 15, 1)  # 60-75 degrees
    elif parameter == "rockMassRating":
        return round(40 + random.random() * 40, 1)  # 40-80 RMR
    elif parameter == "weatheringDegree":
        return round(random.random() * 5, 1)  # 0-5 scale
    else:
        return round(random.random() * 100, 2)  # Default range