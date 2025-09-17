import joblib
import numpy as np
from pathlib import Path
from typing import Dict, Any, List
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

class SVMModel:
    def __init__(self, model_path: Path = settings.SVM_MODEL_PATH):
        try:
            self.model = joblib.load(model_path)
            logger.info(f"SVM model loaded from {model_path}")
        except Exception as e:
            logger.error(f"Failed to load SVM model: {e}")
            self.model = None
    
    def predict(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make slope stability predictions using the SVM model.
        
        Args:
            features: Dictionary with feature values
            
        Returns:
            Dictionary with prediction results
        """
        if self.model is None:
            logger.warning("SVM model not loaded, using mock prediction")
            return self._generate_mock_prediction(features)
        
        # Extract features relevant to slope stability
        feature_names = [
            "slopeAngle", "rockMassRating", "discontinuitySpacing",
            "discontinuityOrientation", "rainfallIntensity"
        ]
        
        # Create feature array
        X = np.array([[features.get(feature, 0.0) for feature in feature_names]])
        
        # Make prediction (0 = stable, 1 = unstable)
        prediction = self.model.predict(X)[0]
        
        # If model supports probability, get it
        if hasattr(self.model, "predict_proba"):
            probability = self.model.predict_proba(X)[0, 1]  # Probability of instability
        else:
            # Convert decision function to pseudo-probability
            decision = self.model.decision_function(X)[0]
            probability = 1 / (1 + np.exp(-decision))  # Sigmoid function
        
        # Generate DEM analysis data based on slope parameters
        slope_angle = features.get("slopeAngle", 45)
        rock_mass_rating = features.get("rockMassRating", 50)
        
        # Generate a realistic slope profile
        def generate_slope_profile():
            points = 50
            profile = []
            
            # Base terrain height
            base_height = 100
            
            # Generate slope profile with roughness proportional to RMR
            roughness_factor = 1 - (rock_mass_rating / 100)  # Higher RMR = lower roughness
            
            for i in range(points):
                # Combine sine waves of different frequencies for natural-looking terrain
                slow_wave = np.sin(i / 10) * 20
                medium_wave = np.sin(i / 4) * 10
                fast_wave = np.sin(i / 2) * 5
                
                # Add some randomness based on slope parameters
                randomness = roughness_factor * np.random.random() * 15
                
                # Combine waves with some randomness
                height = base_height + slow_wave + medium_wave * roughness_factor + fast_wave * roughness_factor + randomness
                
                profile.append(float(height))
            
            return profile
        
        # Stability recommendations
        recommendations = []
        if probability > 0.3:
            recommendations.append("Monitor discontinuities for signs of movement")
        if probability > 0.5:
            recommendations.append("Implement rock bolting or anchoring")
        if probability > 0.7:
            recommendations.append("Consider redesigning slope angle or adding benches")
        
        # Calculate volume estimate
        slope_height = features.get("slopeHeight", 100)
        rock_density = features.get("rockDensity", 2500)
        potential_volume = slope_height * rock_density * 0.01 * probability
        
        dem_analysis = {
            "slopeProfile": generate_slope_profile(),
            "roughnessIndex": 0.3 + (features.get("weatheringDegree", 3) / 5 * 0.7),  # Scale 0.3-1.0
            "volumeEstimate": float(potential_volume),
            "elevationChange": float((np.random.random() * 4) - 2),  # -2 to +2 meters
            "stabilityScore": float(1 - probability)  # Inverse of probability of failure
        }
        
        result = {
            "slopeStabilityScore": float(1 - probability),  # Higher score = more stable
            "instabilityRisk": float(probability),
            "potentialVolume": float(potential_volume),
            "recommendedActions": recommendations,
            "demAnalysis": dem_analysis,
            "modelType": "svm"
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
        # Extract key features for slope stability prediction
        slope_angle = features.get("slopeAngle", 60)
        rock_mass_rating = features.get("rockMassRating", 50)
        discontinuity_spacing = features.get("discontinuitySpacing", 1)
        discontinuity_orientation = features.get("discontinuityOrientation", 45)
        rainfall = features.get("rainfallIntensity", 20)
        
        # Simple heuristic for stability prediction
        angle_factor = min(1.0, slope_angle / 90)
        rmr_factor = max(0.0, 1 - (rock_mass_rating / 100))  # Lower RMR = higher risk
        disc_factor = max(0.0, 1 - (discontinuity_spacing / 3))  # Smaller spacing = higher risk
        
        # Calculate probability of instability
        probability = (angle_factor * 0.4 + rmr_factor * 0.3 + disc_factor * 0.2 + min(1.0, rainfall / 100) * 0.1)
        probability = min(max(probability, 0.1), 0.9)  # Keep within reasonable range
        
        # Generate DEM analysis data based on slope parameters
        def generate_slope_profile():
            points = 50
            profile = []
            
            # Base terrain height
            base_height = 100
            
            # Generate slope profile with roughness proportional to RMR
            roughness_factor = 1 - (rock_mass_rating / 100)  # Higher RMR = lower roughness
            
            for i in range(points):
                # Combine sine waves of different frequencies for natural-looking terrain
                slow_wave = np.sin(i / 10) * 20
                medium_wave = np.sin(i / 4) * 10
                fast_wave = np.sin(i / 2) * 5
                
                # Add some randomness based on slope parameters
                randomness = roughness_factor * np.random.random() * 15
                
                # Combine waves with some randomness
                height = base_height + slow_wave + medium_wave * roughness_factor + fast_wave * roughness_factor + randomness
                
                profile.append(float(height))
            
            return profile
        
        # Stability recommendations
        recommendations = []
        if probability > 0.3:
            recommendations.append("Monitor discontinuities for signs of movement")
        if probability > 0.5:
            recommendations.append("Implement rock bolting or anchoring")
        if probability > 0.7:
            recommendations.append("Consider redesigning slope angle or adding benches")
        
        # Calculate volume estimate
        slope_height = features.get("slopeHeight", 100)
        rock_density = features.get("rockDensity", 2500)
        potential_volume = slope_height * rock_density * 0.01 * probability
        
        dem_analysis = {
            "slopeProfile": generate_slope_profile(),
            "roughnessIndex": 0.3 + (features.get("weatheringDegree", 3) / 5 * 0.7),  # Scale 0.3-1.0
            "volumeEstimate": float(potential_volume),
            "elevationChange": float((np.random.random() * 4) - 2),  # -2 to +2 meters
            "stabilityScore": float(1 - probability)  # Inverse of probability of failure
        }
        
        return {
            "slopeStabilityScore": float(1 - probability),  # Higher score = more stable
            "instabilityRisk": float(probability),
            "potentialVolume": float(potential_volume),
            "recommendedActions": recommendations,
            "demAnalysis": dem_analysis,
            "modelType": "svm (mock)"
        }