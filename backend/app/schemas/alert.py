"""
Alert schemas for the Twilio-based multi-channel alert system
"""

from pydantic import BaseModel, Field, EmailStr
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime

class AlertLevel(str, Enum):
    """Alert risk levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EMERGENCY = "emergency"

class AlertChannel(str, Enum):
    """Alert communication channels"""
    SMS = "sms"
    WHATSAPP = "whatsapp"
    VOICE = "voice"
    EMAIL = "email"

class AlertStatus(str, Enum):
    """Alert statuses"""
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    ACKNOWLEDGED = "acknowledged"
    FAILED = "failed"
    ESCALATED = "escalated"

class GeoPoint(BaseModel):
    """Geographic point"""
    lat: float
    lon: float

class GeofenceArea(BaseModel):
    """Geofence area for contact targeting"""
    name: str
    points: List[GeoPoint]

class ContactInfo(BaseModel):
    """Contact information for alerts"""
    name: str = Field(..., description="Contact name")
    phone: str = Field(..., description="Contact phone number including country code")
    email: Optional[str] = Field(None, description="Contact email address")
    geofence: Optional[List[Dict[str, Any]]] = Field(default_factory=list, description="List of geofence areas")

class AlertData(BaseModel):
    """Alert data for sending notifications"""
    alert_id: str = Field(..., description="Unique identifier for the alert")
    risk_level: AlertLevel = Field(..., description="Risk level for the alert")
    location: Dict[str, float] = Field(..., description="Location coordinates with lat and lon")
    timestamp: datetime = Field(default_factory=datetime.now, description="Alert timestamp")
    message: str = Field(..., description="Alert message content")
    sensor_data: Dict[str, Any] = Field(default_factory=dict, description="Key sensor readings")
    dashboard_url: Optional[str] = Field(None, description="URL to view the alert on dashboard")

class AlertResponse(BaseModel):
    """Response for alert operations"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None

class AlertAcknowledgment(BaseModel):
    """Alert acknowledgment data"""
    alert_id: str
    contact_phone: str
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)

class AlertSummary(BaseModel):
    """Alert summary data for analytics"""
    total_alerts: int
    by_level: Dict[str, int]
    by_status: Dict[str, int]
    avg_ack_time_seconds: float
    escalation_count: int
    delivery_rate: float  # percentage
    time_period: str  # e.g., "daily", "weekly", "monthly"
    date_range: Dict[str, str]  # start and end dates