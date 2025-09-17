import joblib
import numpy as np
from pathlib import Path
from typing import Dict, Any, List
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

class RandomForestModel:
    def __init__(self, model_path: Path = settings.RANDOM_FOREST_MODEL_PATH):
        try:
            self.model = joblib.load(model_path)
            logger.info(f"Random Forest model loaded from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load Random Forest model: {e}")
            self.model = None
    
    def predict(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make landslide probability predictions using the Random Forest model.
        
        Args:
            features: Dictionary with feature values
            
        Returns:
            Dictionary with prediction results
        """
        if self.model is None:
            logger.warning("Random Forest model not loaded, using mock prediction")
            return self._generate_mock_prediction(features)
        
        # Extract features relevant to landslide prediction
        feature_names = [
            "slopeAngle", "slopeHeight", "rockMassRating", 
            "rainfallIntensity", "seismicActivity", "weatheringDegree"
        ]
        
        # Create feature array
        X = np.array([[features.get(feature, 0.0) for feature in feature_names]])
        
        # Make prediction
        probability = self.model.predict_proba(X)[0, 1]  # Probability of landslide
        
        # Calculate feature importance
        if hasattr(self.model, "feature_importances_"):
            importance = self.model.feature_importances_
            feature_importance = dict(zip(feature_names, importance))
        else:
            feature_importance = {}
        
        # Determine landslide-specific recommendations
        recommendations = []
        if probability > 0.3:
            recommendations.append("Monitor slope for signs of progressive movement")
        if probability > 0.5:
            recommendations.append("Implement drainage systems to reduce water pressure")
        if probability > 0.7:
            recommendations.append("Consider slope stabilization measures (retaining walls, anchors)")
        
        # Calculate potential runout distance based on slope and height
        slope_angle = features.get("slopeAngle", 45)
        slope_height = features.get("slopeHeight", 100)
        runout_distance = slope_height * (1.5 + 0.5 * probability) * np.cos(np.radians(slope_angle))
        
        result = {
            "landslideRisk": float(probability),
            "runoutDistance": float(runout_distance),
            "featureImportance": feature_importance,
            "recommendedActions": recommendations,
            "modelType": "random_forest"
        }
        
        return result
        
    def _generate_mock_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a mock prediction when the model is not available.
        
        Args:
            features: Dictionary with feature values
            
        Returns:
            Dictionary with mock prediction results
        """
        # Calculate landslide risk based on key features
        slope_angle = features.get("slopeAngle", 60)
        slope_height = features.get("slopeHeight", 100)
        rainfall = features.get("rainfallIntensity", 20)
        weathering = features.get("weatheringDegree", 3)
        
        # Simple heuristic for landslide probability
        slope_factor = min(1.0, slope_angle / 90) * min(1.0, slope_height / 200)
        water_factor = min(1.0, rainfall / 150) * min(1.0, weathering / 5)
        
        # Combined risk calculation
        probability = (slope_factor * 0.6 + water_factor * 0.4)
        probability = min(max(probability, 0.1), 0.95)  # Keep within reasonable range
        
        # Calculate potential runout distance
        runout_distance = slope_height * (1.5 + 0.5 * probability) * np.cos(np.radians(slope_angle))
        
        # Generate mock feature importance
        feature_names = [
            "slopeAngle", "slopeHeight", "rockMassRating", 
            "rainfallIntensity", "seismicActivity", "weatheringDegree"
        ]
        mock_importance = np.array([0.3, 0.25, 0.1, 0.2, 0.05, 0.1])  # Reasonable mock weights
        feature_importance = dict(zip(feature_names, mock_importance))
        
        # Generate landslide-specific recommendations
        recommendations = []
        if probability > 0.3:
            recommendations.append("Monitor slope for signs of progressive movement")
        if probability > 0.5:
            recommendations.append("Implement drainage systems to reduce water pressure")
        if rainfall > 50:
            recommendations.append("Install rain gauges to monitor precipitation levels")
        if probability > 0.7:
            recommendations.append("Consider slope stabilization measures (retaining walls, anchors)")
        
        return {
            "landslideRisk": float(probability),
            "runoutDistance": float(runout_distance),
            "featureImportance": feature_importance,
            "recommendedActions": recommendations,
            "modelType": "random_forest (mock)"
        }