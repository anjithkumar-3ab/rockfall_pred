"""
Prediction interface for making predictions using trained models.

This module provides functions for making predictions using trained models,
handling prediction input validation, and generating prediction explanations.
"""

import logging
import os
import json
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.pipeline import Pipeline

from rockfall_prediction.models.persistence import load_model_pipeline, find_latest_model

logger = logging.getLogger(__name__)

class PredictionError(Exception):
    """Exception raised for errors in the prediction process."""
    pass

def validate_prediction_input(
    data: pd.DataFrame,
    expected_features: List[str],
    allow_extra_features: bool = True
) -> pd.DataFrame:
    """
    Validate input data for prediction.
    
    Parameters
    ----------
    data : pd.DataFrame
        Input data for prediction
    expected_features : List[str]
        List of expected feature names
    allow_extra_features : bool, optional
        Whether to allow extra features in input data, by default True
        
    Returns
    -------
    pd.DataFrame
        Validated input data with features in expected order
    """
    # Check if input data is empty
    if data is None or data.empty:
        raise PredictionError("Input data is empty")
    
    # Check if all expected features are present
    missing_features = [f for f in expected_features if f not in data.columns]
    if missing_features:
        raise PredictionError(f"Missing required features: {missing_features}")
    
    # Remove extra features if not allowed
    if not allow_extra_features:
        extra_features = [f for f in data.columns if f not in expected_features]
        if extra_features:
            logger.warning(f"Removing extra features: {extra_features}")
            data = data.drop(columns=extra_features)
    
    # Reorder columns to match expected features
    return data[expected_features]

def predict_rockfall_risk(
    data: pd.DataFrame,
    model_pipeline: Optional[Dict[str, Any]] = None,
    model_path: Optional[str] = None,
    model_dir: str = "models",
    return_probability: bool = True,
    explanation: bool = False
) -> Tuple[np.ndarray, Optional[Dict[str, Any]]]:
    """
    Make rockfall risk predictions using a trained model.
    
    Parameters
    ----------
    data : pd.DataFrame
        Input data for prediction
    model_pipeline : Optional[Dict[str, Any]], optional
        Pre-loaded model pipeline, by default None
    model_path : Optional[str], optional
        Path to the model pipeline file, by default None
    model_dir : str, optional
        Directory containing saved models, by default "models"
    return_probability : bool, optional
        Whether to return probability estimates, by default True
    explanation : bool, optional
        Whether to generate prediction explanations, by default False
        
    Returns
    -------
    Tuple[np.ndarray, Optional[Dict[str, Any]]]
        Tuple of (predictions, explanation if requested)
    """
    # Load the model pipeline if not provided
    if model_pipeline is None:
        if model_path is None:
            # Find the latest model
            model_path = find_latest_model(model_dir, "rockfall_model")
            
            if model_path is None:
                raise PredictionError(f"No rockfall models found in {model_dir}")
        
        # Load the model pipeline
        model_pipeline = load_model_pipeline(model_path)
    
    # Extract components from the pipeline
    model = model_pipeline['model']
    preprocessor = model_pipeline['preprocessor']
    feature_names = model_pipeline['feature_names']
    
    # Validate input data
    try:
        data = validate_prediction_input(data, feature_names)
    except PredictionError as e:
        logger.error(f"Input validation error: {e}")
        raise
    
    # Apply preprocessing
    if preprocessor is not None:
        try:
            X_processed = preprocessor.transform(data)
        except Exception as e:
            logger.error(f"Error in preprocessing: {e}")
            raise PredictionError(f"Preprocessing error: {e}")
    else:
        X_processed = data.values
    
    # Make predictions
    try:
        # Check if the model has predict_proba method
        has_predict_proba = hasattr(model, 'predict_proba') and callable(getattr(model, 'predict_proba'))
        
        if return_probability and has_predict_proba:
            predictions = model.predict_proba(X_processed)
            # For binary classification, return probabilities of positive class
            if predictions.shape[1] == 2:
                predictions = predictions[:, 1]
        else:
            predictions = model.predict(X_processed)
        
        # Generate explanations if requested
        explanation_data = None
        if explanation:
            explanation_data = generate_prediction_explanation(model, X_processed, data, feature_names, model_pipeline)
        
        return predictions, explanation_data
    
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise PredictionError(f"Prediction error: {e}")

def generate_prediction_explanation(
    model: BaseEstimator,
    X_processed: np.ndarray,
    raw_data: pd.DataFrame,
    feature_names: List[str],
    model_pipeline: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Generate explanations for model predictions.
    
    Parameters
    ----------
    model : BaseEstimator
        Trained model
    X_processed : np.ndarray
        Processed input data
    raw_data : pd.DataFrame
        Raw input data
    feature_names : List[str]
        Names of input features
    model_pipeline : Dict[str, Any]
        Model pipeline components
        
    Returns
    -------
    Dict[str, Any]
        Explanation data
    """
    explanation = {
        'feature_importance': {},
        'prediction_factors': [],
        'uncertainty': None,
        'model_info': {}
    }
    
    # Add model info
    if 'model_type' in model_pipeline:
        explanation['model_info']['model_type'] = model_pipeline['model_type']
    
    # Add feature importance if available
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
        importance_dict = dict(zip(feature_names, importances))
        # Sort by importance
        sorted_importances = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)
        explanation['feature_importance'] = dict(sorted_importances)
        
        # Add top prediction factors
        top_n = min(5, len(feature_names))
        top_features = [f for f, _ in sorted_importances[:top_n]]
        
        for feature in top_features:
            if feature in raw_data.columns:
                value = raw_data[feature].iloc[0]
                explanation['prediction_factors'].append({
                    'feature': feature,
                    'value': value,
                    'importance': float(importance_dict[feature])
                })
    
    # Add coefficients for linear models
    elif hasattr(model, 'coef_'):
        coeffs = model.coef_
        if coeffs.ndim > 1:
            coeffs = coeffs[0]  # Take first class for multi-class models
        
        coef_dict = dict(zip(feature_names, coeffs))
        # Sort by absolute magnitude
        sorted_coefs = sorted(coef_dict.items(), key=lambda x: abs(x[1]), reverse=True)
        explanation['feature_importance'] = dict(sorted_coefs)
        
        # Add top prediction factors
        top_n = min(5, len(feature_names))
        top_features = [f for f, _ in sorted_coefs[:top_n]]
        
        for feature in top_features:
            if feature in raw_data.columns:
                value = raw_data[feature].iloc[0]
                explanation['prediction_factors'].append({
                    'feature': feature,
                    'value': value,
                    'coefficient': float(coef_dict[feature])
                })
    
    return explanation

def predict_from_json(
    json_data: str,
    model_dir: str = "models"
) -> Dict[str, Any]:
    """
    Make predictions from JSON input data.
    
    Parameters
    ----------
    json_data : str
        JSON string containing input data
    model_dir : str, optional
        Directory containing saved models, by default "models"
        
    Returns
    -------
    Dict[str, Any]
        Dictionary containing predictions and metadata
    """
    try:
        # Parse JSON data
        data_dict = json.loads(json_data)
        
        # Convert to DataFrame
        if isinstance(data_dict, list):
            data = pd.DataFrame(data_dict)
        else:
            data = pd.DataFrame([data_dict])
        
        # Make predictions
        predictions, explanation = predict_rockfall_risk(
            data=data,
            model_dir=model_dir,
            return_probability=True,
            explanation=True
        )
        
        # Prepare response
        response = {
            'predictions': predictions.tolist(),
            'input_features': data.to_dict(orient='records')[0],
            'timestamp': pd.Timestamp.now().isoformat(),
        }
        
        if explanation:
            response['explanation'] = explanation
        
        return response
    
    except Exception as e:
        logger.error(f"Error predicting from JSON: {e}")
        return {
            'error': str(e),
            'timestamp': pd.Timestamp.now().isoformat()
        }

def batch_predict(
    data: pd.DataFrame,
    model_dir: str = "models",
    output_file: Optional[str] = None
) -> pd.DataFrame:
    """
    Make batch predictions on a dataset.
    
    Parameters
    ----------
    data : pd.DataFrame
        Input data for prediction
    model_dir : str, optional
        Directory containing saved models, by default "models"
    output_file : Optional[str], optional
        Path to save prediction results, by default None
        
    Returns
    -------
    pd.DataFrame
        DataFrame with input data and predictions
    """
    try:
        # Make predictions
        predictions, _ = predict_rockfall_risk(
            data=data,
            model_dir=model_dir,
            return_probability=True,
            explanation=False
        )
        
        # Add predictions to the input data
        result_df = data.copy()
        result_df['predicted_risk'] = predictions
        
        # Classify risk levels
        result_df['risk_category'] = pd.cut(
            result_df['predicted_risk'], 
            bins=[0, 0.2, 0.4, 0.6, 0.8, 1.0],
            labels=['Very Low', 'Low', 'Moderate', 'High', 'Very High']
        )
        
        # Save results if output file is provided
        if output_file:
            result_df.to_csv(output_file, index=False)
            logger.info(f"Prediction results saved to {output_file}")
        
        return result_df
    
    except Exception as e:
        logger.error(f"Error in batch prediction: {e}")
        raise