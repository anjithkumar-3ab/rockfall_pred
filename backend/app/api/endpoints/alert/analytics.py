"""
Alert analytics API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException
import logging
from typing import Dict, Any, List
from datetime import datetime, timedelta
from app.services.redis_service import redis_service
from app.schemas.alert import AlertStatus, AlertSummary, AlertResponse

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/analytics", response_model=AlertResponse)
async def get_alert_analytics() -> Dict[str, Any]:
    """
    Get alert analytics data
    
    Returns:
        JSON response with alert analytics data
    """
    try:
        # Get alert statistics
        stats = redis_service.get_alert_stats()
        
        if not stats:
            return AlertResponse(
                success=True,
                message="No alert data available",
                data={
                    "statistics": {
                        "total_alerts": 0,
                        "escalation_count": 0,
                        "ack_count": 0,
                        "avg_ack_time_seconds": 0,
                    },
                    "statsByCategory": {
                        "byLevel": {"low": 0, "medium": 0, "high": 0, "emergency": 0},
                        "byStatus": {
                            "pending": 0, "sent": 0, "delivered": 0,
                            "acknowledged": 0, "failed": 0, "escalated": 0
                        }
                    },
                    "recentAlerts": [],
                    "deliveryTrends": []
                }
            ).dict()
            
        # Format statistics data
        statistics = {
            "total_alerts": stats.get("total_alerts", 0),
            "escalation_count": stats.get("escalation_count", 0),
            "ack_count": stats.get("ack_count", 0),
            "avg_ack_time_seconds": stats.get("avg_ack_time_seconds", 0),
            "delivery_rate": stats.get("delivery_rate", 0)
        }
        
        # Format by-category statistics
        by_level = {"low": 0, "medium": 0, "high": 0, "emergency": 0}
        by_status = {
            "pending": 0, "sent": 0, "delivered": 0,
            "acknowledged": 0, "failed": 0, "escalated": 0
        }
        
        # Parse stats data
        for key, value in stats.items():
            if key.startswith("level:"):
                level = key.split(":", 1)[1]
                if level in by_level:
                    by_level[level] = value
            elif key.startswith("status:"):
                status = key.split(":", 1)[1]
                if status in by_status:
                    by_status[status] = value
                    
        # Get recent alerts
        # This is a simplification - in a real implementation we'd query a database
        # Here we'll just use our Redis cache to get alert IDs and details
        alert_keys = redis_service.client.keys("alert:*")
        alert_keys = [k for k in alert_keys if k.startswith("alert:") and not k.startswith("alert:ack:") 
                    and not k.startswith("alert:contacts:") and not k.startswith("alert:stats")]
        
        recent_alerts = []
        for key in alert_keys[:10]:  # Limit to 10 most recent
            # Extract alert ID from key
            alert_id = key.split(":", 1)[1]
            
            # Get alert details
            alert_details = redis_service.get_alert_details(alert_id)
            if alert_details.get("success"):
                alert_data = alert_details.get("alert_data", {})
                alert_data["alert_id"] = alert_id
                recent_alerts.append(alert_data)
                
        # Sort by timestamp, newest first
        recent_alerts.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        
        # Generate mock delivery trends (in a real app, this would come from historical data)
        delivery_trends = []
        today = datetime.now()
        
        for i in range(7):
            date = today - timedelta(days=i)
            date_str = date.strftime("%Y-%m-%d")
            
            # Simple mock data - in a real app this would be actual data
            delivery_trends.append({
                "date": date_str,
                "delivered": max(0, statistics.get("total_alerts", 10) // 7 - i),
                "acknowledged": max(0, statistics.get("ack_count", 5) // 7 - i),
                "escalated": max(0, statistics.get("escalation_count", 2) // 7 - i)
            })
            
        # Reverse to show oldest to newest
        delivery_trends.reverse()
        
        return AlertResponse(
            success=True,
            message="Alert analytics retrieved successfully",
            data={
                "statistics": statistics,
                "statsByCategory": {
                    "byLevel": by_level,
                    "byStatus": by_status
                },
                "recentAlerts": recent_alerts,
                "deliveryTrends": delivery_trends
            }
        ).dict()
    except Exception as e:
        logger.error(f"Error retrieving alert analytics: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error retrieving alert analytics: {str(e)}")