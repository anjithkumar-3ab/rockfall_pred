"""
Sensor data schemas for validation and serialization
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional, Dict, Any

class SensorData(BaseModel):
    """Schema for sensor data"""
    sensor_id: str = Field(..., description="Unique identifier for the sensor")
    timestamp: str = Field(..., description="ISO format timestamp of the measurement")
    rainfall_mm: float = Field(..., description="Rainfall in millimeters")
    vibration_acceleration: float = Field(..., description="Vibration acceleration in g")
    tilt_angle: float = Field(..., description="Tilt angle in degrees")
    displacement_mm: float = Field(..., description="Displacement in millimeters")
    temperature_C: float = Field(..., description="Temperature in Celsius")
    humidity_percent: float = Field(..., description="Humidity percentage")
    wind_speed_kmh: float = Field(..., description="Wind speed in kilometers per hour")
    
    class Config:
        json_schema_extra = {
            "example": {
                "sensor_id": "SENSOR001",
                "timestamp": datetime.now().isoformat(),
                "rainfall_mm": 5.2,
                "vibration_acceleration": 0.03,
                "tilt_angle": 0.5,
                "displacement_mm": 0.8,
                "temperature_C": 22.5,
                "humidity_percent": 65.3,
                "wind_speed_kmh": 12.7
            }
        }
        
class SensorDataResponse(BaseModel):
    """Response schema for sensor data operations"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None