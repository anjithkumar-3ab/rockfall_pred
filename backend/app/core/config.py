from pydantic import BaseModel
from typing import List
import os
from pathlib import Path

class Settings(BaseModel):
    # API Configuration
    API_V1_PREFIX: str = "/api/v1"
    
    # CORS Settings
    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Model paths - adjust based on actual paths
    BASE_MODEL_DIR: Path = Path(os.path.dirname(os.path.abspath(__file__))).parent.parent / "ml_project" / "rockfall_prediction" / "models"
    YOLO_MODEL_PATH: Path = BASE_MODEL_DIR / "best.pt"
    XGBOOST_MODEL_PATH: Path = BASE_MODEL_DIR / "xgb_rockfall_model.joblib"
    RANDOM_FOREST_MODEL_PATH: Path = BASE_MODEL_DIR / "random_forest_landslide_classifier.joblib"
    SVM_MODEL_PATH: Path = BASE_MODEL_DIR / "svm_slope_stability_model.joblib"
    
    # Data paths
    DATA_DIR: Path = Path(os.path.dirname(os.path.abspath(__file__))).parent.parent / "ml_project" / "data"
    UPLOAD_DIR: Path = Path(os.path.dirname(os.path.abspath(__file__))).parent / "uploads"
    
    # Ensure directories exist
    def __init__(self, **data):
        super().__init__(**data)
        os.makedirs(self.UPLOAD_DIR, exist_ok=True)

settings = Settings()