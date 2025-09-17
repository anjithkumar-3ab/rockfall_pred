"""
API integration for rockfall prediction models.

This module provides utilities to integrate the ML models with the front-end API,
handle requests/responses, and manage data conversion between formats.
"""

import json
import logging
import os
from typing import Any, Dict, List, Optional, Union

import numpy as np
import pandas as pd

from rockfall_prediction.models.prediction import predict_from_json, batch_predict
from rockfall_prediction.models.persistence import load_model_pipeline, find_latest_model

logger = logging.getLogger(__name__)

class RockfallPredictionService:
    """
    Service class for integrating rockfall prediction models with the API.
    """
    
    def __init__(
        self, 
        model_dir: str = "models",
        model_path: Optional[str] = None,
        load_model: bool = True
    ):
        """
        Initialize the prediction service.
        
        Parameters
        ----------
        model_dir : str, optional
            Directory containing saved models, by default "models"
        model_path : Optional[str], optional
            Specific model path to use, by default None (use latest)
        load_model : bool, optional
            Whether to load the model at initialization, by default True
        """
        self.model_dir = model_dir
        self.model_path = model_path
        self.model_pipeline = None
        
        if load_model:
            self.load_model()
    
    def load_model(self) -> bool:
        """
        Load the prediction model.
        
        Returns
        -------
        bool
            True if model loaded successfully, False otherwise
        """
        try:
            if self.model_path is None:
                self.model_path = find_latest_model(self.model_dir, "rockfall_model")
                
                if self.model_path is None:
                    logger.error(f"No rockfall models found in {self.model_dir}")
                    return False
            
            self.model_pipeline = load_model_pipeline(self.model_path)
            logger.info(f"Model loaded from {self.model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            return False
    
    def predict(
        self, 
        data: Union[Dict, List[Dict], pd.DataFrame],
        return_probability: bool = True,
        explanation: bool = True
    ) -> Dict[str, Any]:
        """
        Make predictions using the loaded model.
        
        Parameters
        ----------
        data : Union[Dict, List[Dict], pd.DataFrame]
            Input data for prediction
        return_probability : bool, optional
            Whether to return probability estimates, by default True
        explanation : bool, optional
            Whether to generate prediction explanations, by default True
            
        Returns
        -------
        Dict[str, Any]
            Prediction results and metadata
        """
        # Check if model is loaded
        if self.model_pipeline is None:
            success = self.load_model()
            if not success:
                return {'error': 'Model not available'}
        
        try:
            # Convert input to DataFrame if needed
            if isinstance(data, dict):
                df = pd.DataFrame([data])
            elif isinstance(data, list):
                df = pd.DataFrame(data)
            else:
                df = data
            
            from rockfall_prediction.models.prediction import predict_rockfall_risk
            
            # Make predictions
            predictions, explanation_data = predict_rockfall_risk(
                data=df,
                model_pipeline=self.model_pipeline,
                return_probability=return_probability,
                explanation=explanation
            )
            
            # Prepare response
            response = {
                'predictions': predictions.tolist(),
                'input_shape': df.shape,
                'timestamp': pd.Timestamp.now().isoformat(),
            }
            
            # Add risk categories
            if return_probability:
                risk_categories = []
                for prob in predictions:
                    if prob < 0.2:
                        category = 'Very Low'
                    elif prob < 0.4:
                        category = 'Low'
                    elif prob < 0.6:
                        category = 'Moderate'
                    elif prob < 0.8:
                        category = 'High'
                    else:
                        category = 'Very High'
                    risk_categories.append(category)
                
                response['risk_categories'] = risk_categories
            
            if explanation and explanation_data:
                response['explanation'] = explanation_data
            
            return response
            
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return {'error': str(e)}

    def handle_request(self, request_data: str) -> str:
        """
        Handle a prediction request from the API.
        
        Parameters
        ----------
        request_data : str
            JSON string containing request data
            
        Returns
        -------
        str
            JSON string with prediction response
        """
        try:
            # Parse request data
            request = json.loads(request_data)
            
            # Extract prediction data
            prediction_data = request.get('data', {})
            options = request.get('options', {})
            
            # Get prediction options
            return_probability = options.get('returnProbability', True)
            explanation = options.get('explanation', True)
            
            # Make predictions
            response = self.predict(
                data=prediction_data,
                return_probability=return_probability,
                explanation=explanation
            )
            
            # Add request ID if provided
            if 'requestId' in request:
                response['requestId'] = request['requestId']
            
            # Convert to JSON
            return json.dumps(response)
            
        except Exception as e:
            logger.error(f"Error handling request: {e}")
            error_response = {
                'error': str(e),
                'timestamp': pd.Timestamp.now().isoformat()
            }
            
            # Add request ID if provided
            try:
                request = json.loads(request_data)
                if 'requestId' in request:
                    error_response['requestId'] = request['requestId']
            except:
                pass
            
            return json.dumps(error_response)

def create_sample_prediction(
    model_dir: str = "models",
    output_file: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a sample prediction with explanations.
    
    Parameters
    ----------
    model_dir : str, optional
        Directory containing saved models, by default "models"
    output_file : Optional[str], optional
        Path to save the sample prediction, by default None
        
    Returns
    -------
    Dict[str, Any]
        Sample prediction results
    """
    # Create sample input data
    sample_data = {
        # Geological parameters
        "slope_angle": 45.0,  # degrees
        "rock_mass_rating": 65.0,  # RMR scale
        "discontinuity_density": 8.5,  # per meter
        "weathering_grade": 3.0,  # scale 1-5
        
        # Environmental parameters
        "rainfall_mm": 120.0,  # mm in last 24 hours
        "temperature_delta": 15.0,  # degree C change
        "freeze_thaw_cycles": 4.0,  # cycles in last month
        "seismic_activity": 0.8,  # scale 0-5
        
        # Historical data
        "previous_rockfalls": 2.0,  # count in last year
        "previous_rainfall_events": 5.0,  # significant events in last year
        "maintenance_frequency": 2.0,  # times per year
        
        # Human factors
        "excavation_activity": 1.0,  # binary 0/1
        "traffic_vibration": 3.5,  # scale 1-5
        "drainage_quality": 2.0  # scale 1-5
    }
    
    # Convert to JSON
    sample_json = json.dumps(sample_data)
    
    # Get prediction
    prediction = predict_from_json(sample_json, model_dir)
    
    # Save to file if requested
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(prediction, f, indent=2)
        logger.info(f"Sample prediction saved to {output_file}")
    
    return prediction

def convert_frontend_data_to_ml_input(form_data: Dict[str, Any]) -> Dict[str, float]:
    """
    Convert frontend form data to ML model input format.
    
    Parameters
    ----------
    form_data : Dict[str, Any]
        Form data from frontend
        
    Returns
    -------
    Dict[str, float]
        Formatted input data for ML model
    """
    # Define mapping from frontend fields to model input fields
    field_mapping = {
        # Geological parameters
        "geological.slopeAngle": "slope_angle",
        "geological.rockMassRating": "rock_mass_rating",
        "geological.discontinuityDensity": "discontinuity_density",
        "geological.weatheringGrade": "weathering_grade",
        
        # Environmental parameters
        "environmental.rainfall": "rainfall_mm",
        "environmental.temperatureDelta": "temperature_delta",
        "environmental.freezeThawCycles": "freeze_thaw_cycles",
        "environmental.seismicActivity": "seismic_activity",
        
        # Historical data
        "historical.previousRockfalls": "previous_rockfalls",
        "historical.rainfallEvents": "previous_rainfall_events",
        "historical.maintenanceFrequency": "maintenance_frequency",
        
        # Human factors
        "humanFactors.excavationActivity": "excavation_activity",
        "humanFactors.trafficVibration": "traffic_vibration",
        "humanFactors.drainageQuality": "drainage_quality"
    }
    
    # Convert the data
    ml_input = {}
    
    for frontend_field, ml_field in field_mapping.items():
        # Handle nested fields
        keys = frontend_field.split('.')
        value = form_data
        for key in keys:
            if key in value:
                value = value[key]
            else:
                value = None
                break
        
        # Convert to float and add to input
        if value is not None:
            try:
                ml_input[ml_field] = float(value)
            except (TypeError, ValueError):
                logger.warning(f"Could not convert {frontend_field} to float")
    
    return ml_input

def format_prediction_for_frontend(prediction_result: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format prediction results for frontend display.
    
    Parameters
    ----------
    prediction_result : Dict[str, Any]
        Prediction results from model
        
    Returns
    -------
    Dict[str, Any]
        Formatted results for frontend
    """
    # Extract the prediction value (assuming single prediction)
    prediction_value = None
    if 'predictions' in prediction_result and len(prediction_result['predictions']) > 0:
        prediction_value = prediction_result['predictions'][0]
    
    # Extract risk category
    risk_category = None
    if 'risk_categories' in prediction_result and len(prediction_result['risk_categories']) > 0:
        risk_category = prediction_result['risk_categories'][0]
    elif prediction_value is not None:
        if prediction_value < 0.2:
            risk_category = 'Very Low'
        elif prediction_value < 0.4:
            risk_category = 'Low'
        elif prediction_value < 0.6:
            risk_category = 'Moderate'
        elif prediction_value < 0.8:
            risk_category = 'High'
        else:
            risk_category = 'Very High'
    
    # Format explanation data
    recommendations = []
    key_factors = []
    
    if 'explanation' in prediction_result and prediction_result['explanation']:
        explanation = prediction_result['explanation']
        
        # Extract feature importance
        if 'feature_importance' in explanation and explanation['feature_importance']:
            # Get top factors
            top_factors = list(explanation['feature_importance'].items())[:5]
            
            for feature, importance in top_factors:
                # Format feature name for display
                display_name = ' '.join(feature.replace('_', ' ').title().split())
                
                key_factors.append({
                    'name': display_name,
                    'importance': round(float(importance), 3)
                })
        
        # Generate recommendations based on prediction factors
        if 'prediction_factors' in explanation and explanation['prediction_factors']:
            for factor in explanation['prediction_factors']:
                feature = factor.get('feature', '')
                value = factor.get('value', 0)
                
                # Generate recommendation based on feature
                recommendation = generate_recommendation(feature, value, risk_category)
                if recommendation:
                    recommendations.append(recommendation)
    
    # Prepare formatted result
    formatted_result = {
        'riskScore': round(prediction_value, 3) if prediction_value is not None else None,
        'riskCategory': risk_category,
        'timestamp': prediction_result.get('timestamp', pd.Timestamp.now().isoformat()),
        'keyFactors': key_factors,
        'recommendations': recommendations
    }
    
    return formatted_result

def generate_recommendation(feature: str, value: float, risk_category: Optional[str]) -> Optional[Dict[str, str]]:
    """
    Generate a recommendation based on a feature and its value.
    
    Parameters
    ----------
    feature : str
        Feature name
    value : float
        Feature value
    risk_category : Optional[str]
        Risk category
        
    Returns
    -------
    Optional[Dict[str, str]]
        Recommendation object with title and description
    """
    # Define recommendation templates based on features
    recommendations = {
        'slope_angle': {
            'high': {
                'title': 'Reduce Slope Angle',
                'description': 'The slope angle is high at {value}°. Consider slope stabilization measures or reducing the angle where possible.'
            }
        },
        'rock_mass_rating': {
            'low': {
                'title': 'Improve Rock Mass Quality',
                'description': 'The rock mass rating is low at {value}. Consider rock bolting, shotcrete, or other stabilization measures.'
            }
        },
        'discontinuity_density': {
            'high': {
                'title': 'Address Discontinuities',
                'description': 'High discontinuity density ({value} per meter) detected. Consider filling or sealing fractures to reduce water infiltration.'
            }
        },
        'rainfall_mm': {
            'high': {
                'title': 'Improve Drainage',
                'description': 'High rainfall ({value} mm) recorded. Implement or improve drainage systems to reduce water pressure in the slope.'
            }
        },
        'freeze_thaw_cycles': {
            'high': {
                'title': 'Mitigate Freeze-Thaw Effects',
                'description': 'Multiple freeze-thaw cycles ({value}) recorded. Consider protective measures such as covering exposed rock faces.'
            }
        },
        'previous_rockfalls': {
            'high': {
                'title': 'Increase Monitoring',
                'description': 'Previous rockfall events ({value}) recorded. Increase monitoring frequency and install early warning systems.'
            }
        },
        'excavation_activity': {
            'high': {
                'title': 'Regulate Excavation',
                'description': 'Excavation activity detected. Implement controlled blasting techniques and minimize vibration.'
            }
        },
        'traffic_vibration': {
            'high': {
                'title': 'Reduce Vibration',
                'description': 'High traffic vibration ({value}/5) detected. Consider traffic management or vibration dampening measures.'
            }
        },
        'drainage_quality': {
            'low': {
                'title': 'Improve Drainage Systems',
                'description': 'Poor drainage quality ({value}/5) detected. Improve or install new drainage systems to reduce water pressure.'
            }
        }
    }
    
    # Check if feature has recommendations
    if feature not in recommendations:
        return None
    
    # Determine if the value is high or low
    is_high = False
    is_low = False
    
    if feature in ['slope_angle', 'discontinuity_density', 'rainfall_mm', 'temperature_delta', 
                  'freeze_thaw_cycles', 'seismic_activity', 'previous_rockfalls', 
                  'excavation_activity', 'traffic_vibration']:
        # For these features, high values increase risk
        thresholds = {
            'slope_angle': 35.0,
            'discontinuity_density': 5.0,
            'rainfall_mm': 50.0,
            'temperature_delta': 10.0,
            'freeze_thaw_cycles': 2.0,
            'seismic_activity': 1.0,
            'previous_rockfalls': 1.0,
            'excavation_activity': 0.5,
            'traffic_vibration': 3.0
        }
        
        threshold = thresholds.get(feature, 0)
        is_high = value >= threshold
    
    elif feature in ['rock_mass_rating', 'drainage_quality']:
        # For these features, low values increase risk
        thresholds = {
            'rock_mass_rating': 60.0,
            'drainage_quality': 3.0
        }
        
        threshold = thresholds.get(feature, 5)
        is_low = value <= threshold
    
    # Only return recommendations for risk-increasing factors
    if is_high and 'high' in recommendations[feature]:
        rec = recommendations[feature]['high']
        rec['description'] = rec['description'].format(value=value)
        return rec
    
    if is_low and 'low' in recommendations[feature]:
        rec = recommendations[feature]['low']
        rec['description'] = rec['description'].format(value=value)
        return rec
    
    return None