"""
Unit tests for the ensemble model with error handling
"""
import os
import sys
import logging
import unittest
from unittest.mock import patch, MagicMock
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import model classes
from app.models.ensemble_model import EnsembleModel
from app.models.xgboost_model import XGBoostModel
from app.models.random_forest_model import RandomForestModel
from app.models.svm_model import SVMModel
from app.models.yolo_model import YoloModel

class TestEnsembleModel(unittest.TestCase):
    """Test the ensemble model's error handling capabilities"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Create a sample features dictionary for testing
        self.test_features = {
            "slopeAngle": 65.0,
            "slopeHeight": 120.0,
            "rockMassRating": 55.0,
            "discontinuitySpacing": 0.8,
            "discontinuityOrientation": 40.0,
            "rockDensity": 2700.0,
            "rainfallIntensity": 45.0,
            "seismicActivity": 0.2,
            "temperatureVariation": 15.0,
            "weatheringDegree": 3.0,
            "previousRockfalls": 2.0,
            "timeSinceLastEvent": 180.0,
            "blastingActivity": True,
            "excavationNearby": False,
        }
    
    def test_ensemble_normal_operation(self):
        """Test ensemble model with all individual models working correctly"""
        ensemble = EnsembleModel()
        result = ensemble.predict(self.test_features)
        
        # Check that the result has the expected fields
        self.assertIn("probabilityOfFailure", result)
        self.assertIn("severityLevel", result)
        self.assertIn("recommendedActions", result)
        self.assertIn("confidenceLevel", result)
        
        # Check that confidence is in the expected range for normal operation
        self.assertGreaterEqual(result["confidenceLevel"], 0.8)
        self.assertLessEqual(result["confidenceLevel"], 0.95)
        
        # Verify no fallback models are reported when all models work
        self.assertNotIn("fallbackModels", result)
    
    @patch.object(XGBoostModel, 'predict')
    def test_ensemble_with_xgboost_failure(self, mock_xgboost_predict):
        """Test ensemble model when XGBoost model fails"""
        # Make XGBoost model throw an exception
        mock_xgboost_predict.side_effect = Exception("XGBoost model failure")
        
        ensemble = EnsembleModel()
        result = ensemble.predict(self.test_features)
        
        # Check that prediction still works despite XGBoost failure
        self.assertIn("probabilityOfFailure", result)
        self.assertIn("fallbackModels", result)
        self.assertIn("xgboost", result["fallbackModels"])
        
        # Check that confidence is reduced due to fallback
        self.assertLess(result["confidenceLevel"], 0.85)
    
    @patch.object(RandomForestModel, 'predict')
    @patch.object(XGBoostModel, 'predict')
    def test_ensemble_with_multiple_failures(self, mock_xgboost_predict, mock_rf_predict):
        """Test ensemble model when multiple models fail"""
        # Make models throw exceptions
        mock_xgboost_predict.side_effect = Exception("XGBoost model failure")
        mock_rf_predict.side_effect = Exception("Random Forest model failure")
        
        ensemble = EnsembleModel()
        result = ensemble.predict(self.test_features)
        
        # Check that prediction still works despite multiple failures
        self.assertIn("probabilityOfFailure", result)
        self.assertIn("fallbackModels", result)
        self.assertIn("xgboost", result["fallbackModels"])
        self.assertIn("random_forest", result["fallbackModels"])
        
        # Check that confidence is further reduced due to multiple fallbacks
        self.assertLess(result["confidenceLevel"], 0.8)
    
    def test_ensemble_historical_predictions(self):
        """Test ensemble model's historical prediction storage and retrieval"""
        ensemble = EnsembleModel()
        
        # Make a few predictions to store in history
        for i in range(3):
            features = dict(self.test_features)
            features["slopeAngle"] += i * 5  # Vary the features slightly
            ensemble.predict(features)
        
        # Get historical predictions
        history = ensemble.get_historical_data(limit=5)
        
        # Verify we have 3 predictions in history
        self.assertEqual(len(history["predictions"]), 3)
        
        # Get a specific prediction by ID
        pred_id = history["predictions"][0]["id"]
        single_pred = ensemble.get_prediction_by_id(pred_id)
        
        # Verify we can retrieve it correctly
        self.assertIsNotNone(single_pred)
        self.assertEqual(single_pred["id"], pred_id)

if __name__ == "__main__":
    unittest.main()