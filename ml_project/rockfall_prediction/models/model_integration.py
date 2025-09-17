"""
Model integration module for rockfall prediction.

This module provides functions to integrate multiple models including traditional ML
models (XGBoost, Random Forest, SVM) with YOLOv8 for visual analysis and DEM-based
3D terrain analysis.
"""

import os
import logging
from typing import Dict, List, Optional, Tuple, Union, Any
import numpy as np
import pandas as pd
import joblib
from sklearn.base import BaseEstimator

# Import project modules
from rockfall_prediction.models.prediction import predict_rockfall_risk, generate_explanation
from rockfall_prediction.models.persistence import load_model_pipeline
from rockfall_prediction.models.yolo_integration import (
    load_yolo_model,
    detect_rockfalls_in_image,
    analyze_rockfall_detections
)
from rockfall_prediction.services.api_integration import format_prediction_for_frontend

logger = logging.getLogger(__name__)

class IntegratedRockfallModel:
    """
    Integrated model that combines multiple prediction approaches.
    """
    
    def __init__(
        self,
        ml_model_path: Optional[str] = None,
        yolo_model_path: Optional[str] = None,
        dem_model_path: Optional[str] = None,
        use_ensemble: bool = True
    ):
        """
        Initialize the integrated model.
        
        Parameters
        ----------
        ml_model_path : Optional[str], optional
            Path to the traditional ML model, by default None
        yolo_model_path : Optional[str], optional
            Path to the YOLOv8 model for visual analysis, by default None
        dem_model_path : Optional[str], optional
            Path to the DEM analysis model, by default None
        use_ensemble : bool, optional
            Whether to use ensemble of multiple models, by default True
        """
        self.ml_pipeline = None
        self.yolo_model = None
        self.dem_model = None
        self.use_ensemble = use_ensemble
        
        # Load ML model if path provided
        if ml_model_path and os.path.exists(ml_model_path):
            logger.info(f"Loading ML model from {ml_model_path}")
            try:
                self.ml_pipeline = load_model_pipeline(ml_model_path)
            except Exception as e:
                logger.error(f"Failed to load ML model: {e}")
        
        # Load YOLO model if path provided
        if yolo_model_path and os.path.exists(yolo_model_path):
            logger.info(f"Loading YOLO model from {yolo_model_path}")
            try:
                from rockfall_prediction.models.yolo_integration import check_yolo_availability, load_yolo_model
                if check_yolo_availability():
                    self.yolo_model = load_yolo_model(yolo_model_path)
            except Exception as e:
                logger.error(f"Failed to load YOLO model: {e}")
        
        # Load DEM model if path provided
        if dem_model_path and os.path.exists(dem_model_path):
            logger.info(f"Loading DEM model from {dem_model_path}")
            try:
                self.dem_model = joblib.load(dem_model_path)
            except Exception as e:
                logger.error(f"Failed to load DEM model: {e}")
    
    def predict(
        self,
        tabular_data: pd.DataFrame,
        image_path: Optional[str] = None,
        dem_data: Optional[Dict] = None,
        return_visual_output: bool = False
    ) -> Tuple[Dict, Optional[np.ndarray]]:
        """
        Make an integrated prediction using available models.
        
        Parameters
        ----------
        tabular_data : pd.DataFrame
            Tabular data for traditional ML model
        image_path : Optional[str], optional
            Path to an image for visual analysis, by default None
        dem_data : Optional[Dict], optional
            DEM data for 3D terrain analysis, by default None
        return_visual_output : bool, optional
            Whether to return annotated image, by default False
            
        Returns
        -------
        Tuple[Dict, Optional[np.ndarray]]
            Prediction results and optionally annotated image
        """
        # Initialize results
        prediction_results = {}
        ml_prediction = None
        yolo_results = None
        dem_results = None
        annotated_image = None
        
        # Step 1: Process with YOLO model if available
        if self.yolo_model and image_path and os.path.exists(image_path):
            try:
                detections, annotated_image = detect_rockfalls_in_image(
                    self.yolo_model, 
                    image_path,
                    conf_threshold=0.25
                )
                
                yolo_results = analyze_rockfall_detections(detections)
                
                # Enhance tabular data with YOLO results
                if self.ml_pipeline and yolo_results:
                    from rockfall_prediction.models.yolo_integration import integrate_yolo_with_ml_models
                    tabular_data_enhanced = tabular_data.copy()
                    
                    # Convert tabular data to dict for integration
                    tabular_dict = tabular_data.iloc[0].to_dict() if not tabular_data.empty else {}
                    
                    # Enhance features with YOLO results
                    enhanced_dict = integrate_yolo_with_ml_models(yolo_results, tabular_dict)
                    
                    # Convert back to DataFrame
                    for key, value in enhanced_dict.items():
                        if key not in tabular_data_enhanced.columns:
                            tabular_data_enhanced[key] = value
                        else:
                            tabular_data_enhanced[key] = value
                    
                    # Use enhanced data for ML prediction
                    tabular_data = tabular_data_enhanced
            except Exception as e:
                logger.error(f"Error in YOLO processing: {e}")
        
        # Step 2: Process with DEM model if available
        if self.dem_model and dem_data:
            try:
                # Process DEM data
                dem_results = self._process_dem_data(dem_data)
            except Exception as e:
                logger.error(f"Error in DEM processing: {e}")
        
        # Step 3: Process with ML model if available
        if self.ml_pipeline is not None:
            try:
                # Make prediction with ML model
                ml_prediction, explanation = predict_rockfall_risk(
                    data=tabular_data,
                    model_pipeline=self.ml_pipeline,
                    return_probability=True,
                    explanation=True
                )
            except Exception as e:
                logger.error(f"Error in ML prediction: {e}")
        
        # Step 4: Integrate all predictions
        final_prediction = self._integrate_predictions(
            ml_prediction=ml_prediction, 
            yolo_results=yolo_results,
            dem_results=dem_results
        )
        
        # Format for frontend
        formatted_prediction = format_prediction_for_frontend(final_prediction)
        
        # Add YOLO-specific results if available
        if yolo_results:
            formatted_prediction['visualDetection'] = {
                'detectionCount': yolo_results['total_rockfalls'],
                'significantDetections': yolo_results['significant_rockfalls'],
                'maxRockfallArea': yolo_results['max_rockfall_area'],
                'avgConfidence': yolo_results['average_confidence'],
                'visualRiskLevel': yolo_results['risk_level']
            }
            
            # If we have an image path, store the relative path for frontend
            if image_path:
                # Convert to relative path for frontend
                rel_path = os.path.basename(image_path)
                formatted_prediction['visualDetection']['imageUrl'] = f"/images/{rel_path}"
        
        # Add DEM-specific results if available
        if dem_results:
            formatted_prediction['demAnalysis'] = dem_results
        
        if return_visual_output:
            return formatted_prediction, annotated_image
        else:
            return formatted_prediction, None
    
    def _process_dem_data(self, dem_data: Dict) -> Dict:
        """
        Process DEM data for terrain analysis.
        
        Parameters
        ----------
        dem_data : Dict
            DEM data including elevation values
            
        Returns
        -------
        Dict
            DEM analysis results
        """
        # This is a placeholder for actual DEM processing
        # In a real implementation, this would use the DEM model to analyze terrain
        
        if 'elevation_values' in dem_data and isinstance(dem_data['elevation_values'], list):
            elevation_values = np.array(dem_data['elevation_values'])
            
            # Calculate some basic metrics
            slope_profile = np.gradient(elevation_values)
            roughness = np.std(slope_profile)
            
            # Calculate volume (simple approximation)
            area = dem_data.get('area', 100.0)  # default area in m²
            height_diff = np.max(elevation_values) - np.min(elevation_values)
            volume = area * height_diff * 0.33  # simple approximation
            
            # Previous elevation for comparison
            prev_elevation = dem_data.get('previous_elevation', elevation_values - 0.2)
            elevation_change = np.mean(elevation_values - prev_elevation)
            
            # Stability score - just an example calculation
            stability_score = 1.0 - min(1.0, max(0.0, (roughness / 5.0)))
            
            return {
                'slopeProfile': slope_profile.tolist(),
                'roughnessIndex': float(roughness),
                'volumeEstimate': float(volume),
                'elevationChange': float(elevation_change),
                'stabilityScore': float(stability_score)
            }
        else:
            # Return default values
            return {
                'slopeProfile': [0, 0.1, 0.2, 0.3, 0.2, 0.1, 0],
                'roughnessIndex': 0.1,
                'volumeEstimate': 100.0,
                'elevationChange': 0.0,
                'stabilityScore': 0.9
            }
    
    def _integrate_predictions(
        self,
        ml_prediction: Optional[Union[float, Dict]] = None,
        yolo_results: Optional[Dict] = None,
        dem_results: Optional[Dict] = None
    ) -> Dict:
        """
        Integrate predictions from multiple models.
        
        Parameters
        ----------
        ml_prediction : Optional[Union[float, Dict]], optional
            Prediction from ML model, by default None
        yolo_results : Optional[Dict], optional
            Results from YOLO detection, by default None
        dem_results : Optional[Dict], optional
            Results from DEM analysis, by default None
            
        Returns
        -------
        Dict
            Integrated prediction results
        """
        # Start with default values
        integrated_result = {
            'probabilityOfFailure': 0.0,
            'severityLevel': 'low',
            'potentialVolume': 0.0,
            'runoutDistance': 0.0,
            'recommendedActions': ['No specific recommendations available.'],
            'confidenceLevel': 0.5,
            'warningStatus': 'safe',
            'modelType': 'ensemble' if self.use_ensemble else 'unknown',
            'featureImportance': {}
        }
        
        # Weight factors for different model types
        ml_weight = 0.7
        yolo_weight = 0.2
        dem_weight = 0.1
        
        # If only one model is available, give it full weight
        if ml_prediction is not None and yolo_results is None and dem_results is None:
            ml_weight = 1.0
        elif ml_prediction is None and yolo_results is not None and dem_results is None:
            yolo_weight = 1.0
        elif ml_prediction is None and yolo_results is None and dem_results is not None:
            dem_weight = 1.0
        # If two models are available, split weights
        elif ml_prediction is not None and yolo_results is not None and dem_results is None:
            ml_weight = 0.7
            yolo_weight = 0.3
        elif ml_prediction is not None and yolo_results is None and dem_results is not None:
            ml_weight = 0.7
            dem_weight = 0.3
        elif ml_prediction is None and yolo_results is not None and dem_results is not None:
            yolo_weight = 0.6
            dem_weight = 0.4
        
        # Integrate ML prediction
        if ml_prediction is not None:
            if isinstance(ml_prediction, dict):
                integrated_result.update(ml_prediction)
            else:
                integrated_result['probabilityOfFailure'] = float(ml_prediction)
                
                # Set severity level based on probability
                if integrated_result['probabilityOfFailure'] > 0.75:
                    integrated_result['severityLevel'] = 'very high'
                    integrated_result['warningStatus'] = 'danger'
                elif integrated_result['probabilityOfFailure'] > 0.5:
                    integrated_result['severityLevel'] = 'high'
                    integrated_result['warningStatus'] = 'warning'
                elif integrated_result['probabilityOfFailure'] > 0.25:
                    integrated_result['severityLevel'] = 'moderate'
                    integrated_result['warningStatus'] = 'watch'
        
        # Integrate YOLO results
        if yolo_results:
            yolo_probability = 0.0
            if yolo_results['risk_level'] == 'high':
                yolo_probability = 0.8
            elif yolo_results['risk_level'] == 'medium':
                yolo_probability = 0.5
            elif yolo_results['risk_level'] == 'low':
                yolo_probability = 0.2
            
            # Only combine if ML prediction exists
            if ml_prediction is not None and self.use_ensemble:
                integrated_result['probabilityOfFailure'] = (
                    integrated_result['probabilityOfFailure'] * ml_weight + 
                    yolo_probability * yolo_weight
                ) / (ml_weight + yolo_weight)
            elif ml_prediction is None:
                integrated_result['probabilityOfFailure'] = yolo_probability
            
            # Add recommendations from YOLO
            if yolo_results['significant_rockfalls'] > 0:
                integrated_result['recommendedActions'].append(
                    f"Visual inspection detected {yolo_results['significant_rockfalls']} significant rockfall hazards."
                )
        
        # Integrate DEM results
        if dem_results:
            dem_probability = 0.0
            if dem_results['stabilityScore'] < 0.3:
                dem_probability = 0.9
            elif dem_results['stabilityScore'] < 0.6:
                dem_probability = 0.5
            else:
                dem_probability = 0.1
            
            # Only combine if we have other predictions and using ensemble
            if (ml_prediction is not None or yolo_results is not None) and self.use_ensemble:
                current_weight = ml_weight if ml_prediction is not None else 0
                current_weight += yolo_weight if yolo_results is not None else 0
                
                integrated_result['probabilityOfFailure'] = (
                    integrated_result['probabilityOfFailure'] * current_weight + 
                    dem_probability * dem_weight
                ) / (current_weight + dem_weight)
            elif ml_prediction is None and yolo_results is None:
                integrated_result['probabilityOfFailure'] = dem_probability
            
            # Update volume estimate if available
            if dem_results['volumeEstimate'] > 0:
                integrated_result['potentialVolume'] = dem_results['volumeEstimate']
            
            # Add recommendations from DEM
            if dem_results['elevationChange'] > 0.1:
                integrated_result['recommendedActions'].append(
                    f"3D terrain analysis detected significant elevation changes of {dem_results['elevationChange']:.2f}m."
                )
        
        # Update severity and warning status based on final probability
        probability = integrated_result['probabilityOfFailure']
        if probability > 0.75:
            integrated_result['severityLevel'] = 'very high'
            integrated_result['warningStatus'] = 'danger'
        elif probability > 0.5:
            integrated_result['severityLevel'] = 'high'
            integrated_result['warningStatus'] = 'warning'
        elif probability > 0.25:
            integrated_result['severityLevel'] = 'moderate'
            integrated_result['warningStatus'] = 'watch'
        else:
            integrated_result['severityLevel'] = 'low'
            integrated_result['warningStatus'] = 'safe'
        
        # Generate explanations and recommendations
        if not integrated_result['recommendedActions'] or integrated_result['recommendedActions'] == ['No specific recommendations available.']:
            integrated_result['recommendedActions'] = self._generate_recommendations(
                integrated_result['probabilityOfFailure'],
                integrated_result['severityLevel']
            )
        
        return integrated_result
    
    def _generate_recommendations(self, probability: float, severity: str) -> List[str]:
        """
        Generate recommendations based on risk level.
        
        Parameters
        ----------
        probability : float
            Probability of failure
        severity : str
            Severity level
            
        Returns
        -------
        List[str]
            List of recommendations
        """
        recommendations = []
        
        # Common recommendations
        recommendations.append("Regularly monitor the slope for signs of movement or changes.")
        
        # Add severity-specific recommendations
        if severity == 'very high':
            recommendations.append("IMMEDIATE ACTION REQUIRED: Evacuate and secure the area.")
            recommendations.append("Implement emergency stabilization measures.")
            recommendations.append("Conduct comprehensive geotechnical assessment.")
        elif severity == 'high':
            recommendations.append("Restrict access to the hazard area.")
            recommendations.append("Install monitoring equipment for real-time alerts.")
            recommendations.append("Develop contingency plans for rapid response.")
        elif severity == 'moderate':
            recommendations.append("Increase monitoring frequency during rainfall events.")
            recommendations.append("Consider preventative stabilization measures.")
            recommendations.append("Update risk assessment quarterly.")
        else:  # low
            recommendations.append("Continue routine monitoring protocol.")
            recommendations.append("Inspect after significant rainfall or seismic events.")
        
        # Add probability-specific details
        if probability > 0.9:
            recommendations.append(f"Critical risk level ({probability:.1%}): Failure is imminent.")
        elif probability > 0.7:
            recommendations.append(f"High probability of failure ({probability:.1%}): Prepare for imminent event.")
        elif probability > 0.5:
            recommendations.append(f"Elevated risk ({probability:.1%}): Implement proactive measures.")
        elif probability > 0.3:
            recommendations.append(f"Moderate risk ({probability:.1%}): Increase vigilance and monitoring.")
        
        return recommendations