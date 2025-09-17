"""
WebSocket manager for broadcasting real-time sensor data
"""

import asyncio
import logging
import json
from typing import Dict, Set, List
from fastapi import WebSocket
from app.core.config import settings
from app.services.influxdb_service import influxdb_service

logger = logging.getLogger(__name__)

class ConnectionManager:
    """WebSocket connection manager for handling multiple clients"""
    
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {
            "sensor": set()  # Connections for sensor data
        }
        self.latest_sensor_data: List[dict] = []
        self.broadcasting_task = None
        
    async def connect(self, websocket: WebSocket, client_type: str = "sensor"):
        """
        Connect a WebSocket client
        
        Args:
            websocket (WebSocket): The WebSocket connection
            client_type (str): Type of client (e.g., "sensor")
        """
        if client_type not in self.active_connections:
            self.active_connections[client_type] = set()
            
        await websocket.accept()
        self.active_connections[client_type].add(websocket)
        logger.info(f"New {client_type} WebSocket client connected. Active clients: {len(self.active_connections[client_type])}")
        
        # Send the latest data immediately after connection
        if client_type == "sensor" and self.latest_sensor_data:
            await self.send_personal_message(json.dumps(self.latest_sensor_data), websocket)
        
    def disconnect(self, websocket: WebSocket, client_type: str = "sensor"):
        """
        Disconnect a WebSocket client
        
        Args:
            websocket (WebSocket): The WebSocket connection
            client_type (str): Type of client (e.g., "sensor")
        """
        if client_type in self.active_connections:
            self.active_connections[client_type].remove(websocket)
            logger.info(f"{client_type} WebSocket client disconnected. Remaining clients: {len(self.active_connections[client_type])}")
        
    async def send_personal_message(self, message: str, websocket: WebSocket):
        """
        Send a message to a specific client
        
        Args:
            message (str): The message to send
            websocket (WebSocket): The WebSocket connection
        """
        try:
            await websocket.send_text(message)
        except Exception as e:
            logger.error(f"Error sending personal WebSocket message: {str(e)}")
        
    async def broadcast(self, message: str, client_type: str = "sensor"):
        """
        Broadcast a message to all connected clients of a specific type
        
        Args:
            message (str): The message to send
            client_type (str): Type of client (e.g., "sensor")
        """
        if client_type not in self.active_connections:
            return
            
        disconnected = set()
        for connection in self.active_connections[client_type]:
            try:
                await connection.send_text(message)
            except Exception as e:
                logger.error(f"Error broadcasting WebSocket message: {str(e)}")
                disconnected.add(connection)
                
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection, client_type)
            
    async def start_broadcasting(self):
        """Start the background task to broadcast sensor data periodically"""
        self.broadcasting_task = asyncio.create_task(self.broadcast_sensor_data())
        
    async def broadcast_sensor_data(self):
        """Background task to fetch and broadcast sensor data periodically"""
        while True:
            try:
                if "sensor" in self.active_connections and self.active_connections["sensor"]:
                    # Get the latest sensor data from InfluxDB
                    latest_data = influxdb_service.get_latest_sensor_data(limit=10)
                    
                    if latest_data:
                        self.latest_sensor_data = latest_data
                        await self.broadcast(json.dumps(latest_data), "sensor")
            except Exception as e:
                logger.error(f"Error in broadcast_sensor_data: {str(e)}")
                
            # Sleep for the specified interval
            await asyncio.sleep(settings.WEBSOCKET_UPDATE_INTERVAL)
            
    def get_connection_count(self, client_type: str = "sensor") -> int:
        """
        Get the number of active connections of a specific type
        
        Args:
            client_type (str): Type of client (e.g., "sensor")
            
        Returns:
            int: Number of active connections
        """
        if client_type in self.active_connections:
            return len(self.active_connections[client_type])
        return 0

# Create a global connection manager instance
manager = ConnectionManager()