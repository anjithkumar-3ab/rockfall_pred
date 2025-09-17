from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
from pathlib import Path
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

class Settings(BaseModel):
    # API Configuration
    API_V1_PREFIX: str = "/api/v1"
    
    # CORS Settings
    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"]
    
    # Model paths - adjust based on actual paths
    BASE_MODEL_DIR: Path = Path(os.path.dirname(os.path.abspath(__file__))).parent.parent / "ml_project" / "rockfall_prediction" / "models"
    YOLO_MODEL_PATH: Path = BASE_MODEL_DIR / "best.pt"
    XGBOOST_MODEL_PATH: Path = BASE_MODEL_DIR / "xgb_rockfall_model.joblib"
    RANDOM_FOREST_MODEL_PATH: Path = BASE_MODEL_DIR / "random_forest_landslide_classifier.joblib"
    SVM_MODEL_PATH: Path = BASE_MODEL_DIR / "svm_slope_stability_model.joblib"
    
    # Data paths
    DATA_DIR: Path = Path(os.path.dirname(os.path.abspath(__file__))).parent.parent / "ml_project" / "data"
    UPLOAD_DIR: Path = Path(os.path.dirname(os.path.abspath(__file__))).parent / "uploads"
    
    # InfluxDB Configuration
    INFLUXDB_URL: str = os.getenv("INFLUXDB_URL", "http://localhost:8086")
    INFLUXDB_TOKEN: str = os.getenv("INFLUXDB_TOKEN", "my-token")
    INFLUXDB_ORG: str = os.getenv("INFLUXDB_ORG", "rockfall")
    INFLUXDB_BUCKET: str = os.getenv("INFLUXDB_BUCKET", "sensor_data")
    
    # WebSocket Configuration
    WEBSOCKET_UPDATE_INTERVAL: float = float(os.getenv("WEBSOCKET_UPDATE_INTERVAL", "2.0"))
    
    # DEM Configuration
    DEM_CACHE_DIR: Path = Path(os.path.dirname(os.path.abspath(__file__))).parent.parent / "data" / "dem_cache"
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_PHONE_NUMBER: str = os.getenv("TWILIO_PHONE_NUMBER", "")
    TWILIO_WHATSAPP_NUMBER: str = os.getenv("TWILIO_WHATSAPP_NUMBER", "")
    TWILIO_VALIDATE_REQUESTS: bool = os.getenv("TWILIO_VALIDATE_REQUESTS", "True").lower() == "true"
    
    # Redis Configuration
    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", "6379"))
    REDIS_PASSWORD: str = os.getenv("REDIS_PASSWORD", "")
    REDIS_DB: int = int(os.getenv("REDIS_DB", "0"))
    
    # Alert Configuration
    ALERT_ACK_TIMEOUT_MINUTES: int = int(os.getenv("ALERT_ACK_TIMEOUT_MINUTES", "5"))
    ALERT_ESCALATION_LEVELS: List[str] = json.loads(os.getenv("ALERT_ESCALATION_LEVELS", '["low", "medium", "high", "emergency"]'))
    ALERT_DASHBOARD_URL: str = os.getenv("ALERT_DASHBOARD_URL", "http://localhost:5173/alerts")
    BITLY_ACCESS_TOKEN: str = os.getenv("BITLY_ACCESS_TOKEN", "")
    
    # Contact Configuration
    ALERT_CONTACTS: Dict[str, List[Dict[str, Any]]] = json.loads(os.getenv("ALERT_CONTACTS", '{"low":[], "medium":[], "high":[], "emergency":[]}'))
    
    # Ensure directories exist
    def __init__(self, **data):
        super().__init__(**data)
        os.makedirs(self.UPLOAD_DIR, exist_ok=True)
        os.makedirs(self.DEM_CACHE_DIR, exist_ok=True)

settings = Settings()