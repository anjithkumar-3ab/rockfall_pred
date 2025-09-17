import joblib
import numpy as np
from pathlib import Path
from typing import Dict, Any, List, Tuple
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

class XGBoostModel:
    def __init__(self, model_path: Path = settings.XGBOOST_MODEL_PATH):
        try:
            self.model = joblib.load(model_path)
            logger.info(f"XGBoost model loaded from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load XGBoost model: {e}")
            self.model = None
    
    def predict(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make predictions using the XGBoost model for sensor data.
        
        Args:
            features: Dictionary with feature values
            
        Returns:
            Dictionary with prediction results
        """
        if self.model is None:
            logger.warning("XGBoost model not loaded, using mock prediction")
            return self._generate_mock_prediction(features)
        
        # Extract features in the order expected by the model
        feature_names = [
            "slopeAngle", "slopeHeight", "rockMassRating", "discontinuitySpacing",
            "discontinuityOrientation", "rockDensity", "rainfallIntensity", 
            "seismicActivity", "temperatureVariation", "weatheringDegree",
            "previousRockfalls", "timeSinceLastEvent"
        ]
        
        # Convert boolean features to numeric
        features_dict = dict(features)
        if "blastingActivity" in features_dict:
            features_dict["blastingActivity"] = 1.0 if features_dict["blastingActivity"] else 0.0
        if "excavationNearby" in features_dict:
            features_dict["excavationNearby"] = 1.0 if features_dict["excavationNearby"] else 0.0
        
        # Create feature array
        X = np.array([[features_dict.get(feature, 0.0) for feature in feature_names]])
        
        # Add boolean features
        X = np.column_stack([
            X, 
            np.array([[
                features_dict.get("blastingActivity", 0.0),
                features_dict.get("excavationNearby", 0.0)
            ]])
        ])
        
        # Make prediction
        probability = self.model.predict_proba(X)[0, 1]  # Probability of class 1 (failure)
        
        # Calculate feature importance
        if hasattr(self.model, "feature_importances_"):
            importance = self.model.feature_importances_
            feature_importance = dict(zip(feature_names + ["blastingActivity", "excavationNearby"], importance))
        else:
            feature_importance = {}
        
        # Determine severity based on probability
        severity = "low"
        if probability > 0.75:
            severity = "very high"
        elif probability > 0.5:
            severity = "high"
        elif probability > 0.25:
            severity = "moderate"
        
        # Determine warning status
        warning_status = "safe"
        if probability > 0.7:
            warning_status = "danger"
        elif probability > 0.4:
            warning_status = "warning"
        elif probability > 0.2:
            warning_status = "watch"
        
        # Generate recommendations based on probability
        recommendations = []
        if probability > 0.5:
            recommendations.append("Implement monitoring system for real-time data collection")
        if probability > 0.7:
            recommendations.append("Consider evacuation of personnel from high-risk areas")
        
        result = {
            "probabilityOfFailure": float(probability),
            "severityLevel": severity,
            "warningStatus": warning_status,
            "recommendedActions": recommendations,
            "confidenceLevel": 0.85,  # Assumed confidence level
            "modelType": "xgboost",
            "featureImportance": feature_importance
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
        # Simplified algorithm based on key risk factors
        slope_risk_factor = features.get("slopeAngle", 60) / 90 * features.get("slopeHeight", 100) / 100
        weather_risk_factor = features.get("rainfallIntensity", 20) / 100 + features.get("weatheringDegree", 3) / 5
        history_risk_factor = min(features.get("previousRockfalls", 2) / 10, 1) * (1 - min(features.get("timeSinceLastEvent", 365) / 365, 1))
        human_risk_factor = (0.2 if features.get("blastingActivity", False) else 0) + (0.1 if features.get("excavationNearby", False) else 0)
        
        # Combined probability calculation
        probability = (
            slope_risk_factor * 0.4 + 
            weather_risk_factor * 0.3 + 
            history_risk_factor * 0.2 + 
            human_risk_factor * 0.1
        )
        probability = min(max(probability, 0), 1)
        
        # Determine severity based on probability
        severity = "low"
        if probability > 0.75:
            severity = "very high"
        elif probability > 0.5:
            severity = "high"
        elif probability > 0.25:
            severity = "moderate"
        
        # Warning status determination
        warning_status = "safe"
        if probability > 0.7:
            warning_status = "danger"
        elif probability > 0.4:
            warning_status = "warning"
        elif probability > 0.2:
            warning_status = "watch"
            
        # Generate feature importance mock data
        feature_names = [
            "slopeAngle", "slopeHeight", "rockMassRating", "discontinuitySpacing",
            "discontinuityOrientation", "rockDensity", "rainfallIntensity", 
            "seismicActivity", "temperatureVariation", "weatheringDegree",
            "previousRockfalls", "timeSinceLastEvent", "blastingActivity", "excavationNearby"
        ]
        mock_importance = np.random.random(len(feature_names))
        mock_importance = mock_importance / mock_importance.sum()  # Normalize to sum to 1
        feature_importance = dict(zip(feature_names, mock_importance))
        
        # Generate recommendations
        recommendations = []
        if features.get("rainfallIntensity", 20) > 50:
            recommendations.append("Monitor drainage systems during heavy rainfall")
        if features.get("slopeAngle", 60) > 60:
            recommendations.append("Consider slope reinforcement measures")
        if features.get("previousRockfalls", 0) > 3:
            recommendations.append("Increase monitoring frequency in historically active areas")
        if features.get("blastingActivity", False):
            recommendations.append("Suspend blasting activities during periods of heavy rainfall")
        
        # Add a general recommendation based on severity
        if severity in ["very high", "high"]:
            recommendations.append("Implement evacuation procedures for high-risk areas")
        
        return {
            "probabilityOfFailure": float(probability),
            "severityLevel": severity,
            "warningStatus": warning_status,
            "recommendedActions": recommendations,
            "confidenceLevel": 0.7,  # Lower confidence for mock predictions
            "modelType": "xgboost (mock)",
            "featureImportance": feature_importance
        }