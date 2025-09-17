"""
Redis service for tracking alert acknowledgments and status
"""

import logging
import json
import redis
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from app.core.config import settings
from app.schemas.alert import AlertStatus

logger = logging.getLogger(__name__)

class RedisService:
    """Service for Redis operations related to alerts"""
    
    def __init__(self):
        """Initialize Redis client"""
        try:
            self.client = redis.Redis(
                host=settings.REDIS_HOST,
                port=settings.REDIS_PORT,
                password=settings.REDIS_PASSWORD,
                db=settings.REDIS_DB,
                decode_responses=True
            )
            self.client.ping()  # Test connection
            logger.info("Redis client initialized")
        except redis.ConnectionError as e:
            logger.error(f"Redis connection error: {str(e)}")
            self.client = None
        except Exception as e:
            logger.error(f"Error initializing Redis client: {str(e)}")
            self.client = None
            
    def _get_alert_key(self, alert_id: str) -> str:
        """Get Redis key for an alert"""
        return f"alert:{alert_id}"
        
    def _get_alert_ack_key(self, alert_id: str) -> str:
        """Get Redis key for an alert acknowledgment"""
        return f"alert:ack:{alert_id}"
        
    def _get_alert_contacts_key(self, alert_id: str) -> str:
        """Get Redis key for alert contacts"""
        return f"alert:contacts:{alert_id}"
        
    def _get_alert_stats_key(self) -> str:
        """Get Redis key for alert statistics"""
        return "alert:stats"
        
    def store_alert(self, alert_id: str, alert_data: Dict[str, Any], expiry_hours: int = 72) -> bool:
        """
        Store alert data in Redis
        
        Args:
            alert_id: Unique identifier for the alert
            alert_data: Alert data dictionary
            expiry_hours: Number of hours to keep the alert data
            
        Returns:
            bool: Success status
        """
        try:
            if not self.client:
                logger.error("Redis client not initialized")
                return False
                
            # Set timestamp if not present
            if "timestamp" not in alert_data:
                alert_data["timestamp"] = datetime.now().isoformat()
                
            # Store alert data with expiry
            key = self._get_alert_key(alert_id)
            self.client.set(key, json.dumps(alert_data))
            self.client.expire(key, timedelta(hours=expiry_hours))
            
            # Update statistics
            stats_key = self._get_alert_stats_key()
            self.client.hincrby(stats_key, "total_alerts", 1)
            self.client.hincrby(stats_key, f"level:{alert_data.get('risk_level', 'unknown')}", 1)
            self.client.hincrby(stats_key, f"status:{alert_data.get('status', 'pending')}", 1)
            
            logger.info(f"Alert {alert_id} stored in Redis")
            return True
        except Exception as e:
            logger.error(f"Error storing alert in Redis: {str(e)}")
            return False
            
    def store_alert_contacts(self, alert_id: str, contacts: List[Dict[str, Any]], expiry_hours: int = 72) -> bool:
        """
        Store alert contacts in Redis
        
        Args:
            alert_id: Unique identifier for the alert
            contacts: List of contact dictionaries
            expiry_hours: Number of hours to keep the contacts
            
        Returns:
            bool: Success status
        """
        try:
            if not self.client:
                logger.error("Redis client not initialized")
                return False
                
            # Store contacts with expiry
            key = self._get_alert_contacts_key(alert_id)
            self.client.set(key, json.dumps(contacts))
            self.client.expire(key, timedelta(hours=expiry_hours))
            
            logger.info(f"Alert {alert_id} contacts stored in Redis")
            return True
        except Exception as e:
            logger.error(f"Error storing alert contacts in Redis: {str(e)}")
            return False
            
    def acknowledge_alert(self, alert_id: str, contact_phone: str, message: Optional[str] = None) -> bool:
        """
        Acknowledge an alert
        
        Args:
            alert_id: Unique identifier for the alert
            contact_phone: Phone number acknowledging the alert
            message: Optional message with the acknowledgment
            
        Returns:
            bool: Success status
        """
        try:
            if not self.client:
                logger.error("Redis client not initialized")
                return False
                
            # Get alert data
            key = self._get_alert_key(alert_id)
            alert_data_str = self.client.get(key)
            
            if not alert_data_str:
                logger.error(f"Alert {alert_id} not found in Redis")
                return False
                
            alert_data = json.loads(alert_data_str)
            
            # Store acknowledgment
            ack_key = self._get_alert_ack_key(alert_id)
            ack_data = {
                "contact_phone": contact_phone,
                "timestamp": datetime.now().isoformat(),
                "message": message
            }
            self.client.set(ack_key, json.dumps(ack_data))
            self.client.expire(ack_key, timedelta(hours=72))
            
            # Update alert status
            alert_data["status"] = AlertStatus.ACKNOWLEDGED.value
            alert_data["acknowledged_at"] = datetime.now().isoformat()
            alert_data["acknowledged_by"] = contact_phone
            self.client.set(key, json.dumps(alert_data))
            
            # Update statistics
            stats_key = self._get_alert_stats_key()
            self.client.hincrby(stats_key, f"status:{AlertStatus.ACKNOWLEDGED.value}", 1)
            self.client.hincrby(stats_key, f"status:{alert_data.get('status', 'pending')}", -1)
            
            # Calculate acknowledgment time and update average
            if "timestamp" in alert_data:
                sent_time = datetime.fromisoformat(alert_data["timestamp"])
                ack_time = datetime.now()
                ack_seconds = (ack_time - sent_time).total_seconds()
                
                # Update running average of acknowledgment times
                current_avg = float(self.client.hget(stats_key, "avg_ack_time_seconds") or "0")
                current_count = int(self.client.hget(stats_key, "ack_count") or "0")
                
                if current_count == 0:
                    new_avg = ack_seconds
                else:
                    new_avg = (current_avg * current_count + ack_seconds) / (current_count + 1)
                    
                self.client.hset(stats_key, "avg_ack_time_seconds", new_avg)
                self.client.hincrby(stats_key, "ack_count", 1)
            
            logger.info(f"Alert {alert_id} acknowledged by {contact_phone}")
            return True
        except Exception as e:
            logger.error(f"Error acknowledging alert in Redis: {str(e)}")
            return False
            
    def get_unacknowledged_alerts(self, older_than_minutes: int = None) -> List[Dict[str, Any]]:
        """
        Get unacknowledged alerts
        
        Args:
            older_than_minutes: Only return alerts older than this many minutes
            
        Returns:
            List of unacknowledged alert dictionaries
        """
        try:
            if not self.client:
                logger.error("Redis client not initialized")
                return []
                
            # Get all alert keys
            keys = self.client.keys("alert:*")
            alert_keys = [k for k in keys if k.startswith("alert:") and not k.startswith("alert:ack:") and not k.startswith("alert:contacts:") and not k.startswith("alert:stats")]
            
            unacknowledged = []
            for key in alert_keys:
                alert_data_str = self.client.get(key)
                if not alert_data_str:
                    continue
                    
                alert_data = json.loads(alert_data_str)
                
                # Check if acknowledged
                if alert_data.get("status") == AlertStatus.ACKNOWLEDGED.value:
                    continue
                    
                # Check age if specified
                if older_than_minutes is not None and "timestamp" in alert_data:
                    sent_time = datetime.fromisoformat(alert_data["timestamp"])
                    cutoff_time = datetime.now() - timedelta(minutes=older_than_minutes)
                    
                    if sent_time > cutoff_time:
                        continue
                        
                # Extract alert ID from key
                alert_id = key.split(":", 1)[1]
                alert_data["alert_id"] = alert_id
                unacknowledged.append(alert_data)
                
            return unacknowledged
        except Exception as e:
            logger.error(f"Error getting unacknowledged alerts from Redis: {str(e)}")
            return []
            
    def update_alert_status(self, alert_id: str, status: AlertStatus, details: Optional[Dict[str, Any]] = None) -> bool:
        """
        Update alert status
        
        Args:
            alert_id: Unique identifier for the alert
            status: New status
            details: Additional details about the status update
            
        Returns:
            bool: Success status
        """
        try:
            if not self.client:
                logger.error("Redis client not initialized")
                return False
                
            # Get alert data
            key = self._get_alert_key(alert_id)
            alert_data_str = self.client.get(key)
            
            if not alert_data_str:
                logger.error(f"Alert {alert_id} not found in Redis")
                return False
                
            alert_data = json.loads(alert_data_str)
            
            # Update status
            old_status = alert_data.get("status", "pending")
            alert_data["status"] = status.value
            
            # Add status change timestamp
            status_timestamp_key = f"{status.value}_at"
            alert_data[status_timestamp_key] = datetime.now().isoformat()
            
            # Add any additional details
            if details:
                alert_data.update(details)
                
            # Store updated alert data
            self.client.set(key, json.dumps(alert_data))
            
            # Update statistics
            stats_key = self._get_alert_stats_key()
            self.client.hincrby(stats_key, f"status:{status.value}", 1)
            self.client.hincrby(stats_key, f"status:{old_status}", -1)
            
            # Track escalations
            if status == AlertStatus.ESCALATED:
                self.client.hincrby(stats_key, "escalation_count", 1)
            
            logger.info(f"Alert {alert_id} status updated to {status.value}")
            return True
        except Exception as e:
            logger.error(f"Error updating alert status in Redis: {str(e)}")
            return False
            
    def get_alert_stats(self) -> Dict[str, Any]:
        """
        Get alert statistics
        
        Returns:
            Dictionary with alert statistics
        """
        try:
            if not self.client:
                logger.error("Redis client not initialized")
                return {}
                
            stats_key = self._get_alert_stats_key()
            stats = self.client.hgetall(stats_key)
            
            # Format numeric values
            for key, value in stats.items():
                try:
                    if key in ["total_alerts", "escalation_count", "ack_count"]:
                        stats[key] = int(value)
                    elif key == "avg_ack_time_seconds":
                        stats[key] = float(value)
                    elif key.startswith("level:") or key.startswith("status:"):
                        stats[key] = int(value)
                except ValueError:
                    pass
                    
            # Calculate delivery rate
            sent = stats.get("status:sent", 0)
            delivered = stats.get("status:delivered", 0)
            failed = stats.get("status:failed", 0)
            
            if sent + delivered > 0:
                delivery_rate = delivered / (sent + delivered + failed) if (sent + delivered + failed) > 0 else 0
                stats["delivery_rate"] = delivery_rate
                
            return stats
        except Exception as e:
            logger.error(f"Error getting alert statistics from Redis: {str(e)}")
            return {}
            
    def get_alert_contacts(self, alert_id: str) -> List[Dict[str, Any]]:
        """
        Get contacts for an alert
        
        Args:
            alert_id: Unique identifier for the alert
            
        Returns:
            List of contact dictionaries
        """
        try:
            if not self.client:
                logger.error("Redis client not initialized")
                return []
                
            key = self._get_alert_contacts_key(alert_id)
            contacts_str = self.client.get(key)
            
            if not contacts_str:
                return []
                
            return json.loads(contacts_str)
        except Exception as e:
            logger.error(f"Error getting alert contacts from Redis: {str(e)}")
            return []

# Initialize Redis service
redis_service = RedisService()