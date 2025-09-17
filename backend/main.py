from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router as api_router
from app.core.config import settings
from app.core.websocket_manager import manager

app = FastAPI(
    title="Rockfall Prediction API",
    description="API for rockfall prediction using ensemble ML models",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")

# WebSocket endpoint for sensor data
@app.websocket("/ws/sensor-data")
async def websocket_sensor_endpoint(websocket: WebSocket):
    """WebSocket endpoint for streaming real-time sensor data"""
    await manager.connect(websocket, "sensor")
    try:
        while True:
            # Wait for any message from the client
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket, "sensor")

@app.on_event("startup")
async def startup_event():
    """Start background tasks when application starts"""
    from app.services.alert_monitoring_service import alert_monitoring_service
    
    # Start the WebSocket manager
    await manager.start_broadcasting()
    
    # Start the alert monitoring service
    await alert_monitoring_service.start()
    
    # Start the daily health check task (uncomment once implemented)
    # from app.services.scheduled_task_service import scheduled_task_service
    # await scheduled_task_service.start_daily_health_check_task()

@app.on_event("shutdown")
async def shutdown_event():
    """Stop background tasks when application shuts down"""
    from app.services.alert_monitoring_service import alert_monitoring_service
    
    # Stop the WebSocket manager
    await manager.stop_broadcasting()
    
    # Stop the alert monitoring service
    await alert_monitoring_service.stop()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)