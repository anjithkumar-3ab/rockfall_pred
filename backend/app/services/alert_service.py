"""
Alert service for sending multi-channel alerts based on risk levels
"""

import logging
import uuid
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from geopy.distance import geodesic
from app.core.config import settings
from app.schemas.alert import AlertLevel, AlertStatus, AlertData
from app.services.twilio_service import twilio_service
from app.services.redis_service import redis_service
from app.services.influxdb_service import influxdb_service

logger = logging.getLogger(__name__)

class AlertService:
    """Service for sending alerts across multiple channels"""
    
    def __init__(self):
        """Initialize alert service"""
        self.risk_levels = settings.ALERT_ESCALATION_LEVELS
        self.dashboard_url = settings.ALERT_DASHBOARD_URL
        
    def _generate_alert_id(self) -> str:
        """Generate a unique alert ID"""
        return uuid.uuid4().hex
        
    def _get_contacts_by_risk_level(self, risk_level: str) -> List[Dict[str, Any]]:
        """
        Get contacts for a specific risk level
        
        Args:
            risk_level: Risk level (low, medium, high, emergency)
            
        Returns:
            List of contact dictionaries
        """
        # Get contacts from settings
        all_contacts = settings.ALERT_CONTACTS
        
        # If risk level is not found, use the highest available level
        if risk_level not in all_contacts or not all_contacts[risk_level]:
            available_levels = sorted([level for level in all_contacts.keys() if all_contacts[level]], 
                                     key=lambda x: self.risk_levels.index(x) if x in self.risk_levels else -1,
                                     reverse=True)
            
            if not available_levels:
                logger.warning(f"No contacts defined for risk level {risk_level} or any other level")
                return []
                
            risk_level = available_levels[0]
            
        return all_contacts[risk_level]
        
    def _filter_contacts_by_geofence(self, contacts: List[Dict[str, Any]], location: Dict[str, float]) -> List[Dict[str, Any]]:
        """
        Filter contacts by geofence areas
        
        Args:
            contacts: List of contact dictionaries
            location: Location coordinates with lat and lon
            
        Returns:
            Filtered list of contacts
        """
        if not location:
            return contacts
            
        filtered_contacts = []
        point = (location.get('lat', 0), location.get('lon', 0))
        
        for contact in contacts:
            # If contact has no geofence, include them
            if not contact.get('geofence'):
                filtered_contacts.append(contact)
                continue
                
            # Check if point is inside any of the contact's geofences
            for geofence in contact.get('geofence', []):
                if not geofence.get('points'):
                    continue
                    
                # Check if point is inside the geofence
                # This is a simplified approach - for complex geofences use a proper GIS library
                inside = self._point_in_polygon(point, geofence.get('points', []))
                if inside:
                    filtered_contacts.append(contact)
                    break
                    
        return filtered_contacts
        
    def _point_in_polygon(self, point: tuple, polygon: List[Dict[str, float]]) -> bool:
        """
        Check if a point is inside a polygon using the ray casting algorithm
        
        Args:
            point: (lat, lon) tuple
            polygon: List of points with lat and lon
            
        Returns:
            True if point is inside polygon
        """
        if not polygon:
            return False
            
        # Convert polygon to list of tuples
        poly_points = [(p.get('lat', 0), p.get('lon', 0)) for p in polygon]
        
        # If less than 3 points, not a valid polygon
        if len(poly_points) < 3:
            return False
            
        # Ray casting algorithm
        x, y = point
        inside = False
        
        j = len(poly_points) - 1
        for i in range(len(poly_points)):
            xi, yi = poly_points[i]
            xj, yj = poly_points[j]
            
            intersect = ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi)
            if intersect:
                inside = not inside
                
            j = i
            
        return inside
        
    def _get_recent_sensor_data(self) -> Dict[str, Any]:
        """
        Get recent sensor data for alert context
        
        Returns:
            Dictionary with sensor data
        """
        try:
            # Get latest sensor data from InfluxDB
            sensor_data = influxdb_service.get_latest_sensor_data(limit=1)
            
            if not sensor_data:
                return {}
                
            # Extract relevant sensor readings
            readings = {}
            for key, value in sensor_data[0].items():
                if key not in ['sensor_id', 'timestamp'] and isinstance(value, (int, float)):
                    readings[key] = value
                    
            return readings
        except Exception as e:
            logger.error(f"Error getting sensor data for alert: {str(e)}")
            return {}
            
    def send_alert(self, risk_level: str, location: Dict[str, float], message: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Send an alert based on risk level and location
        
        Args:
            risk_level: Risk level (low, medium, high, emergency)
            location: Location coordinates with lat and lon
            message: Alert message
            context: Additional context information
            
        Returns:
            Dictionary with alert ID and status
        """
        try:
            # Standardize risk level
            risk_level = risk_level.lower()
            if risk_level not in self.risk_levels:
                risk_level = self.risk_levels[0]  # Default to lowest level
                
            # Generate alert ID
            alert_id = self._generate_alert_id()
            
            # Get sensor data
            sensor_data = self._get_recent_sensor_data()
            if context and context.get('sensor_data'):
                sensor_data.update(context.get('sensor_data'))
                
            # Create dashboard URL
            dashboard_url = f"{self.dashboard_url}/alerts/{alert_id}"
            
            # Format message
            formatted_message = twilio_service.format_message(
                risk_level=risk_level,
                message=message,
                sensor_data=sensor_data,
                dashboard_url=dashboard_url
            )
            
            # Get contacts for this risk level
            contacts = self._get_contacts_by_risk_level(risk_level)
            
            # Filter contacts by geofence if location provided
            if location:
                contacts = self._filter_contacts_by_geofence(contacts, location)
                
            if not contacts:
                logger.warning(f"No contacts available for risk level {risk_level} and location {location}")
                return {
                    "success": False,
                    "alert_id": alert_id,
                    "message": "No contacts available for this risk level and location"
                }
                
            # Create alert data
            alert_data = {
                "risk_level": risk_level,
                "location": location,
                "message": message,
                "formatted_message": formatted_message,
                "sensor_data": sensor_data,
                "dashboard_url": dashboard_url,
                "timestamp": datetime.now().isoformat(),
                "status": AlertStatus.PENDING.value,
                "context": context or {}
            }
            
            # Store alert in Redis
            redis_service.store_alert(alert_id, alert_data)
            redis_service.store_alert_contacts(alert_id, contacts)
            
            # Send alerts based on risk level
            results = []
            
            for contact in contacts:
                contact_results = {}
                
                # All levels get SMS
                sms_result = twilio_service.send_sms(
                    to=contact['phone'],
                    message=formatted_message
                )
                contact_results["sms"] = sms_result
                
                # Medium and above get WhatsApp
                if self.risk_levels.index(risk_level) >= self.risk_levels.index("medium"):
                    whatsapp_result = twilio_service.send_whatsapp(
                        to=contact['phone'],
                        message=formatted_message
                    )
                    contact_results["whatsapp"] = whatsapp_result
                    
                # Emergency level gets voice call
                if risk_level == "emergency":
                    # Create shorter message for voice call
                    voice_message = f"Emergency rockfall alert at location {location.get('lat', 0):.6f}, {location.get('lon', 0):.6f}. {message}"
                    
                    voice_result = twilio_service.make_voice_call(
                        to=contact['phone'],
                        message=voice_message
                    )
                    contact_results["voice"] = voice_result
                    
                results.append({
                    "contact": contact['name'],
                    "phone": contact['phone'],
                    "results": contact_results
                })
                
            # Update alert status
            redis_service.update_alert_status(
                alert_id=alert_id,
                status=AlertStatus.SENT,
                details={"delivery_attempts": results}
            )
            
            logger.info(f"Alert {alert_id} sent to {len(contacts)} contacts with risk level {risk_level}")
            
            return {
                "success": True,
                "alert_id": alert_id,
                "message": f"Alert sent to {len(contacts)} contacts",
                "contacts": [c['name'] for c in contacts],
                "risk_level": risk_level,
                "results": results
            }
        except Exception as e:
            logger.error(f"Error sending alert: {str(e)}")
            return {
                "success": False,
                "message": f"Error sending alert: {str(e)}",
                "alert_id": None
            }
            
    def get_alert_details(self, alert_id: str) -> Dict[str, Any]:
        """
        Get details about an alert
        
        Args:
            alert_id: Alert ID
            
        Returns:
            Alert details dictionary
        """
        try:
            # Get alert data from Redis
            key = redis_service._get_alert_key(alert_id)
            alert_data_str = redis_service.client.get(key)
            
            if not alert_data_str:
                return {"success": False, "message": f"Alert {alert_id} not found"}
                
            alert_data = json.loads(alert_data_str)
            
            # Get contacts
            contacts = redis_service.get_alert_contacts(alert_id)
            
            # Get acknowledgment info
            ack_key = redis_service._get_alert_ack_key(alert_id)
            ack_data_str = redis_service.client.get(ack_key)
            ack_data = json.loads(ack_data_str) if ack_data_str else None
            
            # Combine data
            result = {
                "success": True,
                "alert_id": alert_id,
                "alert_data": alert_data,
                "contacts": contacts,
                "acknowledgment": ack_data
            }
            
            return result
        except Exception as e:
            logger.error(f"Error getting alert details: {str(e)}")
            return {
                "success": False,
                "message": f"Error getting alert details: {str(e)}"
            }

# Initialize alert service
alert_service = AlertService()