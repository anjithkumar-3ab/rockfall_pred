"""
Background tasks for monitoring alerts and implementing retry/escalation logic
"""

import asyncio
import logging
from datetime import datetime, timedelta
from app.services.redis_service import redis_service
from app.services.alert_service import alert_service
from app.schemas.alert import AlertStatus
from app.core.config import settings

logger = logging.getLogger(__name__)

class AlertMonitoringService:
    """Service for monitoring unacknowledged alerts and implementing retry/escalation logic"""
    
    def __init__(self):
        """Initialize the alert monitoring service"""
        self.running = False
        self.task = None
        self.ack_timeout_minutes = settings.ALERT_ACK_TIMEOUT_MINUTES
        logger.info("Alert monitoring service initialized")
    
    async def start(self):
        """Start the alert monitoring service"""
        if self.running:
            logger.warning("Alert monitoring service is already running")
            return
            
        self.running = True
        self.task = asyncio.create_task(self._monitor_alerts())
        logger.info("Alert monitoring service started")
    
    async def stop(self):
        """Stop the alert monitoring service"""
        if not self.running:
            logger.warning("Alert monitoring service is not running")
            return
            
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
            self.task = None
        logger.info("Alert monitoring service stopped")
    
    async def _monitor_alerts(self):
        """Monitor unacknowledged alerts and implement retry/escalation logic"""
        while self.running:
            try:
                # Check for unacknowledged alerts that have exceeded the acknowledgment timeout
                unack_alerts = redis_service.get_unacknowledged_alerts(older_than_minutes=self.ack_timeout_minutes)
                
                for alert in unack_alerts:
                    await self._process_unacknowledged_alert(alert)
                
                # Sleep before next check
                await asyncio.sleep(60)  # Check every minute
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in alert monitoring: {str(e)}")
                await asyncio.sleep(60)  # Sleep and retry on error
    
    async def _process_unacknowledged_alert(self, alert):
        """
        Process an unacknowledged alert
        
        Args:
            alert: Alert data dictionary
        """
        try:
            alert_id = alert.get("alert_id")
            risk_level = alert.get("risk_level")
            sent_time = datetime.fromisoformat(alert.get("timestamp", datetime.now().isoformat()))
            status = alert.get("status")
            escalation_count = alert.get("escalation_count", 0)
            
            # Get escalation levels from settings
            escalation_levels = settings.ALERT_ESCALATION_LEVELS
            
            # Skip if the alert is already at the highest risk level and has been escalated multiple times
            if risk_level == escalation_levels[-1] and escalation_count >= 2:
                logger.warning(f"Alert {alert_id} has reached maximum escalation level and count")
                return
                
            # Calculate minutes since sent
            minutes_since_sent = (datetime.now() - sent_time).total_seconds() / 60
            
            # First escalation: Retry the same risk level after ACK timeout
            if escalation_count == 0 and minutes_since_sent >= self.ack_timeout_minutes:
                await self._retry_alert(alert)
                
            # Second escalation: Increase risk level after 2x ACK timeout
            elif escalation_count == 1 and minutes_since_sent >= (self.ack_timeout_minutes * 2):
                await self._escalate_alert(alert)
                
            # Third escalation: Maximum risk level after 3x ACK timeout
            elif escalation_count == 2 and minutes_since_sent >= (self.ack_timeout_minutes * 3):
                await self._emergency_escalate_alert(alert)
                
        except Exception as e:
            logger.error(f"Error processing unacknowledged alert: {str(e)}")
    
    async def _retry_alert(self, alert):
        """
        Retry an alert with the same risk level
        
        Args:
            alert: Alert data dictionary
        """
        try:
            alert_id = alert.get("alert_id")
            risk_level = alert.get("risk_level")
            location = alert.get("location", {})
            message = alert.get("message", "")
            
            logger.info(f"Retrying alert {alert_id} with risk level {risk_level}")
            
            # Add retry message to the original message
            retry_message = f"{message}\n\nThis is a RETRY notification as the original alert was not acknowledged."
            
            # Send the alert again
            result = alert_service.send_alert(
                risk_level=risk_level,
                location=location,
                message=retry_message,
                context={
                    "original_alert_id": alert_id,
                    "retry_count": 1,
                    "sensor_data": alert.get("sensor_data", {})
                }
            )
            
            # Update original alert status
            redis_service.update_alert_status(
                alert_id=alert_id,
                status=AlertStatus.ESCALATED,
                details={
                    "escalation_count": 1,
                    "escalation_time": datetime.now().isoformat(),
                    "retry_alert_id": result.get("alert_id"),
                    "retry_message": retry_message
                }
            )
        except Exception as e:
            logger.error(f"Error retrying alert: {str(e)}")
    
    async def _escalate_alert(self, alert):
        """
        Escalate an alert to a higher risk level
        
        Args:
            alert: Alert data dictionary
        """
        try:
            alert_id = alert.get("alert_id")
            current_risk_level = alert.get("risk_level")
            location = alert.get("location", {})
            message = alert.get("message", "")
            
            # Get escalation levels from settings
            escalation_levels = settings.ALERT_ESCALATION_LEVELS
            
            # Get index of current risk level
            try:
                current_index = escalation_levels.index(current_risk_level)
            except ValueError:
                current_index = 0
                
            # Escalate to next level (or highest if already at second-highest)
            next_index = min(current_index + 1, len(escalation_levels) - 1)
            next_risk_level = escalation_levels[next_index]
            
            logger.info(f"Escalating alert {alert_id} from {current_risk_level} to {next_risk_level}")
            
            # Add escalation message to the original message
            escalation_message = f"{message}\n\nESCALATING from {current_risk_level.upper()} to {next_risk_level.upper()} - previous alerts not acknowledged."
            
            # Send the alert again with escalated risk level
            result = alert_service.send_alert(
                risk_level=next_risk_level,
                location=location,
                message=escalation_message,
                context={
                    "original_alert_id": alert_id,
                    "escalation_count": 2,
                    "original_risk_level": current_risk_level,
                    "sensor_data": alert.get("sensor_data", {})
                }
            )
            
            # Update original alert status
            redis_service.update_alert_status(
                alert_id=alert_id,
                status=AlertStatus.ESCALATED,
                details={
                    "escalation_count": 2,
                    "escalation_time": datetime.now().isoformat(),
                    "escalated_alert_id": result.get("alert_id"),
                    "escalated_risk_level": next_risk_level,
                    "escalation_message": escalation_message
                }
            )
        except Exception as e:
            logger.error(f"Error escalating alert: {str(e)}")
    
    async def _emergency_escalate_alert(self, alert):
        """
        Emergency escalation to highest risk level
        
        Args:
            alert: Alert data dictionary
        """
        try:
            alert_id = alert.get("alert_id")
            current_risk_level = alert.get("risk_level")
            location = alert.get("location", {})
            message = alert.get("message", "")
            
            # Get escalation levels from settings
            escalation_levels = settings.ALERT_ESCALATION_LEVELS
            highest_risk_level = escalation_levels[-1]
            
            logger.warning(f"Emergency escalation of alert {alert_id} to {highest_risk_level}")
            
            # Create emergency message
            emergency_message = f"EMERGENCY ESCALATION: {message}\n\nMULTIPLE ALERTS HAVE NOT BEEN ACKNOWLEDGED. THIS REQUIRES IMMEDIATE ATTENTION."
            
            # Send the alert again with highest risk level
            result = alert_service.send_alert(
                risk_level=highest_risk_level,
                location=location,
                message=emergency_message,
                context={
                    "original_alert_id": alert_id,
                    "escalation_count": 3,
                    "original_risk_level": current_risk_level,
                    "emergency": True,
                    "sensor_data": alert.get("sensor_data", {})
                }
            )
            
            # Update original alert status
            redis_service.update_alert_status(
                alert_id=alert_id,
                status=AlertStatus.ESCALATED,
                details={
                    "escalation_count": 3,
                    "escalation_time": datetime.now().isoformat(),
                    "emergency_alert_id": result.get("alert_id"),
                    "emergency_risk_level": highest_risk_level,
                    "emergency_message": emergency_message
                }
            )
        except Exception as e:
            logger.error(f"Error in emergency escalation: {str(e)}")

# Create a global instance
alert_monitoring_service = AlertMonitoringService()