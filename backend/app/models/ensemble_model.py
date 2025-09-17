import logging
from typing import Dict, Any, List, Optional
import uuid
from datetime import datetime

from app.models.xgboost_model import XGBoostModel
from app.models.random_forest_model import RandomForestModel
from app.models.svm_model import SVMModel
from app.models.yolo_model import YoloModel
from app.schemas.rockfall import RockfallPrediction, DEMAnalysis, VisualDetection

logger = logging.getLogger(__name__)

class EnsembleModel:
    def __init__(self):
        self.xgboost_model = XGBoostModel()
        self.random_forest_model = RandomForestModel()
        self.svm_model = SVMModel()
        self.yolo_model = YoloModel()
        
        # Store historical predictions
        self.historical_predictions = []
    
    def predict(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make ensemble predictions using all available models.
        
        Args:
            features: Dictionary with feature values including optional image
            
        Returns:
            Dictionary with ensemble prediction results
        """
        # Track which models successfully produced predictions
        model_successes = {
            "xgboost": False,
            "random_forest": False,
            "svm": False,
            "yolo": False
        }
        
        # Get predictions from each model with error handling
        try:
            xgb_prediction = self.xgboost_model.predict(features)
            model_successes["xgboost"] = True
            logger.info("XGBoost prediction successful")
        except Exception as e:
            logger.error(f"Error in XGBoost prediction: {e}")
            xgb_prediction = self._generate_fallback_xgboost_prediction(features)
        
        try:
            rf_prediction = self.random_forest_model.predict(features)
            model_successes["random_forest"] = True
            logger.info("Random Forest prediction successful")
        except Exception as e:
            logger.error(f"Error in Random Forest prediction: {e}")
            rf_prediction = self._generate_fallback_rf_prediction(features)
            
        try:
            svm_prediction = self.svm_model.predict(features)
            model_successes["svm"] = True
            logger.info("SVM prediction successful")
        except Exception as e:
            logger.error(f"Error in SVM prediction: {e}")
            svm_prediction = self._generate_fallback_svm_prediction(features)
        
        # Visual detection if image is provided
        visual_detection = None
        if features.get("imageBase64"):
            try:
                yolo_prediction = self.yolo_model.predict_from_base64(features["imageBase64"])
                visual_detection = VisualDetection(
                    detectionCount=yolo_prediction["detectionCount"],
                    significantDetections=yolo_prediction["significantDetections"],
                    maxRockfallArea=yolo_prediction["maxRockfallArea"],
                    avgConfidence=yolo_prediction["avgConfidence"],
                    visualRiskLevel=yolo_prediction["visualRiskLevel"],
                    imageUrl=yolo_prediction.get("imageUrl")
                )
                model_successes["yolo"] = True
                logger.info("YOLO prediction successful")
            except Exception as e:
                logger.error(f"Error in YOLO prediction: {e}")
        
        # Ensemble the predictions with adaptive weighting based on available models
        # Default weights
        weights = {
            "xgboost": 0.4,    # XGBoost has highest weight
            "random_forest": 0.3,  # Random Forest
            "svm": 0.3,        # SVM
            "yolo": 0.0        # YOLO is only used as a modifier
        }
        
        # Adjust weights if some models are using fallback predictions
        if not model_successes["xgboost"] or "fallback" in xgb_prediction.get("modelType", ""):
            weights["xgboost"] *= 0.5  # Reduce weight for fallback predictions
        if not model_successes["random_forest"] or "fallback" in rf_prediction.get("modelType", ""):
            weights["random_forest"] *= 0.5
        if not model_successes["svm"] or "fallback" in svm_prediction.get("modelType", ""):
            weights["svm"] *= 0.5
        
        # Normalize weights to sum to 1
        total_weight = sum(weights.values())
        if total_weight > 0:
            for key in weights:
                weights[key] /= total_weight
        
        # Calculate weighted average probability of failure
        probability = (
            xgb_prediction["probabilityOfFailure"] * weights["xgboost"] +
            rf_prediction["landslideRisk"] * weights["random_forest"] +
            svm_prediction["instabilityRisk"] * weights["svm"]
        )
        
        # If visual detection available, adjust probability
        if visual_detection and visual_detection.detectionCount > 0:
            # Increase probability based on visual risk level
            visual_risk_factor = {
                "low": 0.05,
                "medium": 0.1,
                "high": 0.15
            }.get(visual_detection.visualRiskLevel, 0)
            
            # Apply visual risk adjustment (max 20% contribution)
            probability = probability * 0.8 + visual_risk_factor
            
        # Track which models used fallbacks for reporting
        fallback_models = []
        if "fallback" in xgb_prediction.get("modelType", ""):
            fallback_models.append("xgboost")
        if "fallback" in rf_prediction.get("modelType", ""):
            fallback_models.append("random_forest")
        if "fallback" in svm_prediction.get("modelType", ""):
            fallback_models.append("svm")
        if not model_successes["yolo"] and visual_detection:
            fallback_models.append("yolo")
        
        # Ensure probability is between 0 and 1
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
        
        # Combine recommendations from all models
        recommendations = set()
        recommendations.update(xgb_prediction.get("recommendedActions", []))
        recommendations.update(rf_prediction.get("recommendedActions", []))
        recommendations.update(svm_prediction.get("recommendedActions", []))
        
        # Add general recommendations based on severity
        if severity == "very high" or severity == "high":
            recommendations.add("Implement evacuation procedures for high-risk areas")
        
        # Use SVM's DEM analysis
        dem_analysis = None
        if "demAnalysis" in svm_prediction:
            dem_analysis = DEMAnalysis(**svm_prediction["demAnalysis"])
        
        # Combine feature importance
        feature_importance = {}
        feature_importance.update(xgb_prediction.get("featureImportance", {}))
        
        # Calculate potential volume as average of SVM and derived values
        svm_volume = svm_prediction.get("potentialVolume", 0)
        derived_volume = features.get("slopeHeight", 100) * features.get("rockDensity", 2500) * 0.01 * probability
        potential_volume = (svm_volume + derived_volume) / 2
        
        # Use runout distance from RF model if available, otherwise calculate
        if "runoutDistance" in rf_prediction:
            runout_distance = rf_prediction["runoutDistance"]
        else:
            runout_distance = features.get("slopeHeight", 100) * 1.5 * (1 + probability)
        
        # Calculate confidence level based on which models are using real vs fallback predictions
        # Start with base confidence
        base_confidence = 0.85
        
        # Reduce confidence for each fallback model
        confidence_level = base_confidence
        for model in fallback_models:
            confidence_level *= 0.9  # 10% reduction per fallback
        
        # Ensure confidence stays in reasonable range
        confidence_level = max(min(confidence_level, 0.95), 0.5)
        
        # Create ensemble prediction
        ensemble_prediction = RockfallPrediction(
            probabilityOfFailure=probability,
            severityLevel=severity,
            potentialVolume=potential_volume,
            runoutDistance=runout_distance,
            recommendedActions=list(recommendations),
            confidenceLevel=confidence_level,
            warningStatus=warning_status,
            modelType="ensemble",
            visualDetection=visual_detection,
            demAnalysis=dem_analysis,
            featureImportance=feature_importance,
            fallbackModels=fallback_models if fallback_models else None
        )
        
        # Store prediction in history
        self._store_historical_prediction(features, ensemble_prediction)
        
        return ensemble_prediction.dict()
    
    def _store_historical_prediction(self, features: Dict[str, Any], prediction: RockfallPrediction):
        """Store prediction in history"""
        # Remove image data to save storage
        features_copy = dict(features)
        if "imageBase64" in features_copy:
            del features_copy["imageBase64"]
        
        historical_entry = {
            "id": f"pred-{uuid.uuid4().hex[:8]}",
            "date": datetime.now().isoformat(),
            "inputParams": features_copy,
            "prediction": prediction.dict()
        }
        
        self.historical_predictions.append(historical_entry)
        
        # Keep only last 100 predictions
        if len(self.historical_predictions) > 100:
            self.historical_predictions = self.historical_predictions[-100:]
    
    def get_historical_data(self, limit: int = 10, offset: int = 0):
        """Get historical predictions"""
        # Sort by date descending
        sorted_predictions = sorted(
            self.historical_predictions,
            key=lambda x: x["date"],
            reverse=True
        )
        
        # Apply pagination
        paginated = sorted_predictions[offset:offset + limit]
        
        return {"predictions": paginated}
    
    def get_prediction_by_id(self, prediction_id: str):
        """Get prediction by ID"""
        for pred in self.historical_predictions:
            if pred["id"] == prediction_id:
                return pred
        return None
    
    def _generate_fallback_xgboost_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Generate fallback XGBoost prediction if the model fails"""
        logger.info("Generating fallback XGBoost prediction")
        
        # Simple algorithm based on key risk factors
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
        
        # Generate recommendations
        recommendations = []
        if features.get("rainfallIntensity", 20) > 50:
            recommendations.append("Monitor drainage systems during heavy rainfall")
        if features.get("slopeAngle", 60) > 60:
            recommendations.append("Consider slope reinforcement measures")
        
        return {
            "probabilityOfFailure": float(probability),
            "severityLevel": severity,
            "warningStatus": warning_status,
            "recommendedActions": recommendations,
            "confidenceLevel": 0.65,  # Lower confidence for fallback
            "modelType": "xgboost (fallback)",
            "featureImportance": {}
        }
    
    def _generate_fallback_rf_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Generate fallback Random Forest prediction if the model fails"""
        logger.info("Generating fallback Random Forest prediction")
        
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
        runout_distance = slope_height * (1.5 + 0.5 * probability)
        
        # Generate landslide-specific recommendations
        recommendations = []
        if probability > 0.5:
            recommendations.append("Implement drainage systems to reduce water pressure")
        
        return {
            "landslideRisk": float(probability),
            "runoutDistance": float(runout_distance),
            "featureImportance": {},
            "recommendedActions": recommendations,
            "modelType": "random_forest (fallback)"
        }
    
    def _generate_fallback_svm_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Generate fallback SVM prediction if the model fails"""
        logger.info("Generating fallback SVM prediction")
        
        # Extract key features for slope stability prediction
        slope_angle = features.get("slopeAngle", 60)
        rock_mass_rating = features.get("rockMassRating", 50)
        discontinuity_spacing = features.get("discontinuitySpacing", 1)
        rainfall = features.get("rainfallIntensity", 20)
        
        # Simple heuristic for stability prediction
        angle_factor = min(1.0, slope_angle / 90)
        rmr_factor = max(0.0, 1 - (rock_mass_rating / 100))  # Lower RMR = higher risk
        disc_factor = max(0.0, 1 - (discontinuity_spacing / 3))  # Smaller spacing = higher risk
        
        # Calculate probability of instability
        probability = (angle_factor * 0.4 + rmr_factor * 0.3 + disc_factor * 0.2 + min(1.0, rainfall / 100) * 0.1)
        probability = min(max(probability, 0.1), 0.9)  # Keep within reasonable range
        
        # Simple placeholder for DEM analysis
        dem_analysis = {
            "slopeProfile": [100 + (5 * i) for i in range(20)],  # Simple rising slope
            "roughnessIndex": 0.5,  # Medium roughness
            "volumeEstimate": float(features.get("slopeHeight", 100) * 10),
            "elevationChange": 1.5,  # 1.5m elevation change
            "stabilityScore": float(1 - probability)  # Inverse of probability of failure
        }
        
        # Calculate potential volume estimate
        slope_height = features.get("slopeHeight", 100)
        rock_density = features.get("rockDensity", 2500)
        potential_volume = slope_height * rock_density * 0.01 * probability
        
        # Generate recommendations
        recommendations = []
        if probability > 0.5:
            recommendations.append("Consider slope stabilization measures")
        
        return {
            "slopeStabilityScore": float(1 - probability),  # Higher score = more stable
            "instabilityRisk": float(probability),
            "potentialVolume": float(potential_volume),
            "recommendedActions": recommendations,
            "demAnalysis": dem_analysis,
            "modelType": "svm (fallback)"
        }