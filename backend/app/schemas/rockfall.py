from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Union, Literal
from datetime import datetime

# Input Parameters
class RockfallInputParams(BaseModel):
    # Geological parameters
    slopeAngle: float = Field(..., description="Slope angle in degrees")
    slopeHeight: float = Field(..., description="Slope height in meters")
    rockMassRating: float = Field(..., description="Rock mass rating (RMR) value (0-100)")
    discontinuitySpacing: float = Field(..., description="Discontinuity spacing in meters")
    discontinuityOrientation: float = Field(..., description="Discontinuity orientation in degrees relative to slope face")
    rockDensity: float = Field(..., description="Rock density in kg/m³")
    
    # Environmental parameters
    rainfallIntensity: float = Field(..., description="Rainfall intensity in mm/day")
    seismicActivity: float = Field(..., description="Peak Ground Acceleration (PGA) in g")
    temperatureVariation: float = Field(..., description="Temperature variation in degrees Celsius")
    weatheringDegree: float = Field(..., description="Weathering degree scale from 0-5 (fresh to completely weathered)")
    
    # Historical data
    previousRockfalls: int = Field(..., description="Number of previous rockfall events")
    timeSinceLastEvent: int = Field(..., description="Time since last event in days")
    
    # Human factors
    blastingActivity: bool = Field(..., description="True if blasting is conducted nearby")
    excavationNearby: bool = Field(..., description="True if excavation is conducted nearby")
    
    # Optional image for YOLO detection
    imageBase64: Optional[str] = Field(None, description="Base64 encoded image for visual detection")

# DEM Analysis output
class DEMAnalysis(BaseModel):
    slopeProfile: List[float] = Field(..., description="Array of slope values along profile")
    roughnessIndex: float = Field(..., description="Surface roughness index")
    volumeEstimate: float = Field(..., description="Estimated volume from 3D analysis")
    elevationChange: float = Field(..., description="Change in elevation over time")
    stabilityScore: float = Field(..., description="Calculated stability score")

# Visual Detection output
class VisualDetection(BaseModel):
    detectionCount: int = Field(..., description="Number of rockfalls detected")
    significantDetections: int = Field(..., description="Number of significant rockfalls")
    maxRockfallArea: float = Field(..., description="Area of largest rockfall")
    avgConfidence: float = Field(..., description="Average detection confidence")
    visualRiskLevel: Literal["low", "medium", "high"] = Field(..., description="Risk level from visual analysis")
    imageUrl: Optional[str] = Field(None, description="URL to the annotated image (if available)")

# Prediction output
class RockfallPrediction(BaseModel):
    probabilityOfFailure: float = Field(..., description="Probability of failure (0-1)")
    severityLevel: Literal["low", "moderate", "high", "very high"] = Field(..., description="Categorical severity level")
    potentialVolume: float = Field(..., description="Potential volume in cubic meters")
    runoutDistance: float = Field(..., description="Runout distance in meters")
    recommendedActions: List[str] = Field(..., description="Safety recommendations")
    confidenceLevel: float = Field(..., description="Prediction confidence (0-1)")
    warningStatus: Literal["safe", "watch", "warning", "danger"] = Field(..., description="Overall warning status")
    modelType: Optional[str] = Field(None, description="Model used for prediction")
    
    # Optional components
    visualDetection: Optional[VisualDetection] = Field(None, description="Visual detection results")
    demAnalysis: Optional[DEMAnalysis] = Field(None, description="DEM analysis results")
    featureImportance: Optional[Dict[str, float]] = Field(None, description="Feature importance values")
    fallbackModels: Optional[List[str]] = Field(None, description="List of models using fallback predictions")

# API Response
class ApiResponse(BaseModel):
    success: bool = Field(..., description="Success status")
    data: Optional[Union[RockfallPrediction, Dict, List]] = Field(None, description="Response data")
    error: Optional[str] = Field(None, description="Error message if any")
    timestamp: datetime = Field(default_factory=datetime.now, description="Response timestamp")

# Historical prediction entry
class HistoricalPredictionEntry(BaseModel):
    id: str = Field(..., description="Unique prediction ID")
    date: str = Field(..., description="Date of prediction in ISO format")
    inputParams: RockfallInputParams = Field(..., description="Input parameters used for prediction")
    prediction: RockfallPrediction = Field(..., description="Prediction results")

# Historical data response
class HistoricalData(BaseModel):
    predictions: List[HistoricalPredictionEntry] = Field(..., description="List of historical predictions")

# Monitoring data point
class MonitoringDataPoint(BaseModel):
    timestamp: str = Field(..., description="ISO datetime")
    parameter: str = Field(..., description="Parameter name")
    value: Union[float, bool] = Field(..., description="Parameter value")
    locationId: str = Field(..., description="Location identifier")