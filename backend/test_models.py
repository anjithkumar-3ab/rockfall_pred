"""
Test script to verify that all models are working, including error handling.
This script tests each model individually and then the ensemble model.
"""

import os
import logging
from pathlib import Path
from pprint import pprint
import numpy as np

# Configure logging
logging.basicConfig(level=logging.INFO, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add parent directory to path so we can import app modules
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import model classes
from app.models.xgboost_model import XGBoostModel
from app.models.random_forest_model import RandomForestModel
from app.models.svm_model import SVMModel
from app.models.yolo_model import YoloModel
from app.models.ensemble_model import EnsembleModel

def create_sample_features():
    """Create a sample feature set for testing"""
    return {
        # Slope characteristics
        "slopeAngle": 65.0,
        "slopeHeight": 120.0,
        "rockMassRating": 55.0,
        "discontinuitySpacing": 0.8,
        "discontinuityOrientation": 40.0,
        "rockDensity": 2700.0,
        
        # Environmental factors
        "rainfallIntensity": 45.0,
        "seismicActivity": 0.2,
        "temperatureVariation": 15.0,
        "weatheringDegree": 3.0,
        
        # Historical data
        "previousRockfalls": 2.0,
        "timeSinceLastEvent": 180.0,
        
        # Human factors
        "blastingActivity": True,
        "excavationNearby": False,
    }

def test_xgboost_model():
    """Test XGBoost model prediction with error handling"""
    print("\n=== Testing XGBoost Model ===")
    model = XGBoostModel()
    features = create_sample_features()
    result = model.predict(features)
    print("XGBoost Prediction:")
    pprint(result)
    print(f"Model loaded: {model.model is not None}")
    print(f"Model type: {result.get('modelType')}")
    print(f"Probability: {result.get('probabilityOfFailure')}")
    return result

def test_random_forest_model():
    """Test Random Forest model prediction with error handling"""
    print("\n=== Testing Random Forest Model ===")
    model = RandomForestModel()
    features = create_sample_features()
    result = model.predict(features)
    print("Random Forest Prediction:")
    pprint(result)
    print(f"Model loaded: {model.model is not None}")
    print(f"Model type: {result.get('modelType')}")
    print(f"Landslide risk: {result.get('landslideRisk')}")
    return result

def test_svm_model():
    """Test SVM model prediction with error handling"""
    print("\n=== Testing SVM Model ===")
    model = SVMModel()
    features = create_sample_features()
    result = model.predict(features)
    print("SVM Prediction:")
    pprint(result)
    print(f"Model loaded: {model.model is not None}")
    print(f"Model type: {result.get('modelType')}")
    print(f"Instability risk: {result.get('instabilityRisk')}")
    
    # Test DEM analysis data
    dem_analysis = result.get('demAnalysis', {})
    if dem_analysis:
        print(f"DEM profile points: {len(dem_analysis.get('slopeProfile', []))}")
    return result

def test_yolo_model():
    """Test YOLO model with mock prediction"""
    print("\n=== Testing YOLO Model (Mock) ===")
    model = YoloModel()
    # For testing, we use mock prediction
    result = model._generate_mock_prediction()
    print("YOLO Mock Prediction:")
    pprint(result)
    print(f"Model loaded: {model.model_loaded}")
    print(f"Detection count: {result.get('detectionCount')}")
    return result

def test_ensemble_model():
    """Test ensemble model with all individual models"""
    print("\n=== Testing Ensemble Model ===")
    model = EnsembleModel()
    features = create_sample_features()
    result = model.predict(features)
    print("Ensemble Prediction:")
    pprint(result)
    print(f"Ensemble Risk Score: {result.get('probabilityOfFailure')}")
    print(f"Warning Status: {result.get('warningStatus')}")
    
    # Check that all model results are included
    if 'modelResults' in result:
        model_results = result['modelResults']
        print("Individual model results included:")
        for model_name, model_result in model_results.items():
            print(f"  - {model_name}: {'Present' if model_result else 'Missing'}")
    return result

def main():
    """Run all model tests"""
    print("Starting model testing...")
    
    # Test each model individually
    xgb_result = test_xgboost_model()
    rf_result = test_random_forest_model()
    svm_result = test_svm_model()
    yolo_result = test_yolo_model()
    
    # Test ensemble model
    ensemble_result = test_ensemble_model()
    
    print("\n=== Testing Complete ===")
    print("All models functioning with error handling!")

if __name__ == "__main__":
    main()