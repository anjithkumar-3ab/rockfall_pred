"""
Script to create placeholder model files if they don't exist.
This ensures that the app can run even without real trained models.
"""

import os
import logging
from pathlib import Path
import numpy as np
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
import xgboost as xgb

# Configure logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add parent directory to path so we can import app modules
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import settings
from app.core.config import settings

def create_directory_structure():
    """Create the directory structure for models if it doesn't exist"""
    models_dir = settings.BASE_MODEL_DIR
    
    # Create base models directory
    if not models_dir.exists():
        logger.info(f"Creating models directory: {models_dir}")
        models_dir.mkdir(parents=True, exist_ok=True)
    else:
        logger.info(f"Models directory already exists: {models_dir}")
    
    return models_dir

def create_xgboost_placeholder():
    """Create a placeholder XGBoost model"""
    model_path = settings.XGBOOST_MODEL_PATH
    
    if not model_path.exists():
        logger.info(f"Creating placeholder XGBoost model at: {model_path}")
        
        # Create a simple XGBoost model
        X_dummy = np.random.random((100, 14))  # 14 features
        y_dummy = np.random.randint(0, 2, 100)  # Binary classification
        
        # Initialize and train a simple model
        model = xgb.XGBClassifier(n_estimators=5)
        model.fit(X_dummy, y_dummy)
        
        # Save the model
        joblib.dump(model, model_path)
        logger.info("XGBoost placeholder model created successfully")
    else:
        logger.info(f"XGBoost model already exists at: {model_path}")

def create_random_forest_placeholder():
    """Create a placeholder Random Forest model"""
    model_path = settings.RANDOM_FOREST_MODEL_PATH
    
    if not model_path.exists():
        logger.info(f"Creating placeholder Random Forest model at: {model_path}")
        
        # Create a simple Random Forest model
        X_dummy = np.random.random((100, 6))  # 6 features
        y_dummy = np.random.randint(0, 2, 100)  # Binary classification
        
        # Initialize and train a simple model
        model = RandomForestClassifier(n_estimators=5, random_state=42)
        model.fit(X_dummy, y_dummy)
        
        # Save the model
        joblib.dump(model, model_path)
        logger.info("Random Forest placeholder model created successfully")
    else:
        logger.info(f"Random Forest model already exists at: {model_path}")

def create_svm_placeholder():
    """Create a placeholder SVM model"""
    model_path = settings.SVM_MODEL_PATH
    
    if not model_path.exists():
        logger.info(f"Creating placeholder SVM model at: {model_path}")
        
        # Create a simple SVM model
        X_dummy = np.random.random((100, 5))  # 5 features
        y_dummy = np.random.randint(0, 2, 100)  # Binary classification
        
        # Initialize and train a simple model
        model = SVC(probability=True, random_state=42)
        model.fit(X_dummy, y_dummy)
        
        # Save the model
        joblib.dump(model, model_path)
        logger.info("SVM placeholder model created successfully")
    else:
        logger.info(f"SVM model already exists at: {model_path}")

def create_yolo_placeholder():
    """Create a placeholder YOLO model file
    Note: This will just create an empty file as YOLO models are more complex
    """
    model_path = settings.YOLO_MODEL_PATH
    
    if not model_path.exists():
        logger.info(f"Creating placeholder YOLO model file at: {model_path}")
        
        # Create the directory if it doesn't exist
        model_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create an empty file as a placeholder
        # (this won't actually work as a YOLO model, but will allow the code to detect its presence)
        with open(model_path, 'wb') as f:
            f.write(b'PLACEHOLDER')
        
        logger.info("YOLO placeholder file created successfully")
    else:
        logger.info(f"YOLO model file already exists at: {model_path}")

def check_model_paths():
    """Check if model paths are valid and print their status"""
    models = {
        "XGBoost": settings.XGBOOST_MODEL_PATH,
        "Random Forest": settings.RANDOM_FOREST_MODEL_PATH,
        "SVM": settings.SVM_MODEL_PATH,
        "YOLO": settings.YOLO_MODEL_PATH
    }
    
    print("\nChecking model paths:")
    print("-" * 50)
    
    for name, path in models.items():
        exists = path.exists()
        status = "EXISTS" if exists else "MISSING"
        print(f"{name:15}: {status:8} - {path}")
    
    print("-" * 50)

def main():
    """Create all placeholder models"""
    print("Creating placeholder models for rockfall prediction app...")
    
    try:
        # First create directory structure
        create_directory_structure()
        
        # Create each model placeholder
        create_xgboost_placeholder()
        create_random_forest_placeholder()
        create_svm_placeholder()
        create_yolo_placeholder()
        
        # Check final status of model paths
        check_model_paths()
        
        print("\nPlaceholder models created successfully!")
        print("You can now run the application with mock predictions.")
        
    except Exception as e:
        logger.error(f"Error creating placeholder models: {e}")
        raise

if __name__ == "__main__":
    main()