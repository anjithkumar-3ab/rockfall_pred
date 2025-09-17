"""
API endpoints for sensor data
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, BackgroundTasks
from typing import List, Optional
import logging
from app.schemas.sensor import SensorData, SensorDataResponse
from app.services.influxdb_service import influxdb_service
from app.core.websocket_manager import manager

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/ingest/sensor", response_model=SensorDataResponse)
async def ingest_sensor_data(sensor_data: SensorData, background_tasks: BackgroundTasks):
    """
    Ingest sensor data and store it in InfluxDB
    """
    try:
        # Write data to InfluxDB
        success = influxdb_service.write_sensor_data(sensor_data)
        
        if success:
            # If we have active WebSocket connections, update the latest data
            # This is done in the background to avoid blocking the response
            if manager.get_connection_count("sensor") > 0:
                background_tasks.add_task(
                    manager.broadcast, 
                    sensor_data.model_dump_json(), 
                    "sensor"
                )
            
            return {
                "success": True,
                "message": "Sensor data successfully ingested",
                "data": {"sensor_id": sensor_data.sensor_id}
            }
        else:
            return {
                "success": False,
                "message": "Failed to write sensor data to database",
                "data": None
            }
    except Exception as e:
        logger.error(f"Error ingesting sensor data: {str(e)}")
        return {
            "success": False,
            "message": f"Error ingesting sensor data: {str(e)}",
            "data": None
        }

@router.get("/sensor/latest", response_model=SensorDataResponse)
async def get_latest_sensor_data(sensor_id: Optional[str] = None, limit: int = 10):
    """
    Get latest sensor data
    """
    try:
        latest_data = influxdb_service.get_latest_sensor_data(sensor_id=sensor_id, limit=limit)
        
        return {
            "success": True,
            "message": "Latest sensor data retrieved successfully",
            "data": {"sensors": latest_data}
        }
    except Exception as e:
        logger.error(f"Error retrieving latest sensor data: {str(e)}")
        return {
            "success": False,
            "message": f"Error retrieving latest sensor data: {str(e)}",
            "data": None
        }

@router.websocket("/ws/sensor")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time sensor data
    """
    await manager.connect(websocket, "sensor")
    try:
        # Keep the connection alive
        while True:
            # Wait for any message from client (ping)
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, "sensor")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        manager.disconnect(websocket, "sensor")