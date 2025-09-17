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
        # Get prediction from ensemble model
        prediction = ensemble_model.predict(params.dict())
        
        # Import alert service here to avoid circular imports
        from app.services.alert_service import alert_service
        from app.services.whatsapp_template_service import whatsapp_template_service
        
        # Check if risk level warrants an alert
        warning_status = prediction.get("warningStatus", "safe")
        severity_level = prediction.get("severityLevel", "low")
        probability = prediction.get("probabilityOfFailure", 0)
        
        # Trigger alert for high risk predictions
        if warning_status in ["warning", "danger"] or severity_level in ["high", "very high"] or probability > 0.5:
            # Get location information
            location = {
                "lat": params.latitude if hasattr(params, "latitude") else 0,
                "lon": params.longitude if hasattr(params, "longitude") else 0
            }
            
            # Create alert message
            alert_message = f"Rockfall risk detected with {severity_level} severity and {probability:.1%} probability of failure."
            
            # Additional context from prediction
            context = {
                "prediction": prediction,
                "sensor_data": {
                    "rainfallIntensity": params.rainfallIntensity if hasattr(params, "rainfallIntensity") else 0,
                    "seismicActivity": params.seismicActivity if hasattr(params, "seismicActivity") else 0
                }
            }
            
            # Send regular alert
            alert_result = alert_service.send_alert(
                risk_level=severity_level,
                location=location,
                message=alert_message,
                context=context
            )
            
            # Also send template alert (more reliable for WhatsApp)
            if hasattr(whatsapp_template_service, "send_alert_template"):
                # Get contacts for this risk level
                contacts = alert_service._get_contacts_by_risk_level(severity_level)
                
                # Format date and time for template
                current_date = datetime.now().strftime("%Y-%m-%d")
                current_time = datetime.now().strftime("%H:%M")
                
                # Send template-based alerts to each contact
                for contact in contacts:
                    whatsapp_template_service.send_alert_template(
                        to=contact['phone'],
                        date_str=current_date,
                        time_str=current_time
                    )
            
            # Include alert info in response
            prediction["alert_triggered"] = True
            prediction["alert_id"] = alert_result.get("alert_id")
        else:
            # No alert needed
            prediction["alert_triggered"] = False
        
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