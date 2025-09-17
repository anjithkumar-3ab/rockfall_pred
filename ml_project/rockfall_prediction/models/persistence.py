"""
Model persistence module for saving and loading trained models.

This module provides functions for serializing and deserializing models with
metadata, managing model versions, and handling model registry operations.
"""

import json
import logging
import os
import pickle
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple, Union

import joblib
import pandas as pd
import numpy as np
from sklearn.base import BaseEstimator
from sklearn.pipeline import Pipeline

logger = logging.getLogger(__name__)

def save_model(
    model: Union[BaseEstimator, Pipeline],
    model_dir: str,
    model_name: str,
    metadata: Optional[Dict] = None,
    save_format: str = "joblib",
    compress: int = 3
) -> str:
    """
    Save a trained model to disk with metadata.
    
    Parameters
    ----------
    model : Union[BaseEstimator, Pipeline]
        Trained model to save
    model_dir : str
        Directory to save the model in
    model_name : str
        Name for the saved model file (without extension)
    metadata : Optional[Dict], optional
        Additional metadata to save with the model, by default None
    save_format : str, optional
        Format to use for saving ('joblib', 'pickle'), by default "joblib"
    compress : int, optional
        Compression level (0-9), by default 3
        
    Returns
    -------
    str
        Path to the saved model file
    """
    # Create the model directory if it doesn't exist
    os.makedirs(model_dir, exist_ok=True)
    
    # Prepare metadata
    if metadata is None:
        metadata = {}
    
    # Add timestamp and model type
    metadata.update({
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'model_type': type(model).__name__
    })
    
    # Create paths for model and metadata files
    model_path = os.path.join(model_dir, f"{model_name}")
    if save_format == 'joblib':
        model_path += '.joblib'
        metadata_path = os.path.join(model_dir, f"{model_name}_metadata.json")
    else:
        model_path += '.pkl'
        metadata_path = os.path.join(model_dir, f"{model_name}_metadata.json")
    
    # Save the model
    try:
        if save_format == 'joblib':
            joblib.dump(model, model_path, compress=compress)
        else:
            with open(model_path, 'wb') as f:
                pickle.dump(model, f)
        
        # Save metadata separately
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Model saved to {model_path}")
        logger.info(f"Metadata saved to {metadata_path}")
        
        return model_path
    
    except Exception as e:
        logger.error(f"Error saving model: {e}")
        raise

def load_model(
    model_path: str,
    load_metadata: bool = True
) -> Tuple[Union[BaseEstimator, Pipeline], Optional[Dict]]:
    """
    Load a saved model from disk.
    
    Parameters
    ----------
    model_path : str
        Path to the saved model file
    load_metadata : bool, optional
        Whether to load metadata, by default True
        
    Returns
    -------
    Tuple[Union[BaseEstimator, Pipeline], Optional[Dict]]
        Tuple of (loaded model, metadata if available)
    """
    # Check if the model file exists
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found: {model_path}")
    
    # Determine the model format
    is_joblib = model_path.endswith('.joblib')
    
    # Load the model
    try:
        if is_joblib:
            model = joblib.load(model_path)
        else:
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
        
        metadata = None
        if load_metadata:
            # Construct the metadata path
            metadata_path = model_path.replace('.joblib', '_metadata.json').replace('.pkl', '_metadata.json')
            
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
        
        logger.info(f"Model loaded from {model_path}")
        if metadata:
            logger.info(f"Metadata loaded from {metadata_path}")
        
        return model, metadata
    
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        raise

def save_model_pipeline(
    model: BaseEstimator,
    preprocessor: Any,
    feature_names: List[str],
    target_names: Optional[List[str]] = None,
    model_dir: str = "models",
    model_name: str = "rockfall_model",
    metadata: Optional[Dict] = None,
    additional_artifacts: Optional[Dict[str, Any]] = None
) -> str:
    """
    Save a complete model pipeline including preprocessor and feature names.
    
    Parameters
    ----------
    model : BaseEstimator
        Trained model
    preprocessor : Any
        Data preprocessor (e.g., sklearn.compose.ColumnTransformer)
    feature_names : List[str]
        Names of input features
    target_names : Optional[List[str]], optional
        Names of target variables, by default None
    model_dir : str, optional
        Directory to save the model in, by default "models"
    model_name : str, optional
        Name for the saved model, by default "rockfall_model"
    metadata : Optional[Dict], optional
        Additional metadata, by default None
    additional_artifacts : Optional[Dict[str, Any]], optional
        Additional objects to save with the model, by default None
        
    Returns
    -------
    str
        Path to the saved pipeline file
    """
    # Create a pipeline dictionary
    pipeline = {
        'model': model,
        'preprocessor': preprocessor,
        'feature_names': feature_names,
        'target_names': target_names
    }
    
    # Add any additional artifacts
    if additional_artifacts:
        pipeline.update(additional_artifacts)
    
    # Prepare metadata
    if metadata is None:
        metadata = {}
    
    metadata.update({
        'feature_names': feature_names,
        'target_names': target_names,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'model_type': type(model).__name__,
        'preprocessor_type': type(preprocessor).__name__
    })
    
    # Create the model directory if it doesn't exist
    os.makedirs(model_dir, exist_ok=True)
    
    # Create a timestamp-versioned model name
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    versioned_model_name = f"{model_name}_{timestamp}"
    
    # Save the pipeline
    pipeline_path = os.path.join(model_dir, f"{versioned_model_name}_pipeline.joblib")
    joblib.dump(pipeline, pipeline_path, compress=3)
    
    # Save metadata separately
    metadata_path = os.path.join(model_dir, f"{versioned_model_name}_metadata.json")
    with open(metadata_path, 'w') as f:
        # Convert any non-serializable parts of metadata to strings
        serializable_metadata = {}
        for key, value in metadata.items():
            if isinstance(value, (str, int, float, bool, list, dict)):
                serializable_metadata[key] = value
            else:
                serializable_metadata[key] = str(value)
        
        json.dump(serializable_metadata, f, indent=2)
    
    logger.info(f"Model pipeline saved to {pipeline_path}")
    logger.info(f"Metadata saved to {metadata_path}")
    
    return pipeline_path

def load_model_pipeline(pipeline_path: str) -> Dict[str, Any]:
    """
    Load a saved model pipeline.
    
    Parameters
    ----------
    pipeline_path : str
        Path to the saved pipeline file
        
    Returns
    -------
    Dict[str, Any]
        Dictionary containing the model pipeline components
    """
    # Check if the pipeline file exists
    if not os.path.exists(pipeline_path):
        raise FileNotFoundError(f"Pipeline file not found: {pipeline_path}")
    
    # Load the pipeline
    try:
        pipeline = joblib.load(pipeline_path)
        
        logger.info(f"Model pipeline loaded from {pipeline_path}")
        
        return pipeline
    
    except Exception as e:
        logger.error(f"Error loading model pipeline: {e}")
        raise

def list_saved_models(model_dir: str) -> pd.DataFrame:
    """
    List all saved models in the model directory.
    
    Parameters
    ----------
    model_dir : str
        Directory containing saved models
        
    Returns
    -------
    pd.DataFrame
        DataFrame with information about saved models
    """
    # Check if the directory exists
    if not os.path.exists(model_dir):
        logger.warning(f"Model directory not found: {model_dir}")
        return pd.DataFrame()
    
    models_info = []
    
    # Find all model files
    for filename in os.listdir(model_dir):
        if filename.endswith('.joblib') or filename.endswith('.pkl'):
            # Skip metadata files
            if '_metadata' in filename:
                continue
            
            # Get full path
            filepath = os.path.join(model_dir, filename)
            
            # Get file info
            file_stats = os.stat(filepath)
            file_size = file_stats.st_size / (1024 * 1024)  # Size in MB
            
            # Check if metadata file exists
            metadata_path = filepath.replace('.joblib', '_metadata.json').replace('.pkl', '_metadata.json')
            metadata = {}
            
            if os.path.exists(metadata_path):
                with open(metadata_path, 'r') as f:
                    try:
                        metadata = json.load(f)
                    except:
                        metadata = {}
            
            # Extract information
            model_info = {
                'filename': filename,
                'path': filepath,
                'size_mb': round(file_size, 2),
                'timestamp': metadata.get('timestamp', 'Unknown'),
                'model_type': metadata.get('model_type', 'Unknown')
            }
            
            # Add any other metadata fields
            for key, value in metadata.items():
                if key not in model_info and key != 'feature_names' and key != 'target_names':
                    model_info[key] = value
            
            models_info.append(model_info)
    
    if not models_info:
        logger.info(f"No models found in {model_dir}")
        return pd.DataFrame()
    
    # Convert to DataFrame and sort by timestamp
    models_df = pd.DataFrame(models_info)
    if 'timestamp' in models_df.columns:
        models_df = models_df.sort_values('timestamp', ascending=False)
    
    return models_df

def find_latest_model(model_dir: str, model_name_pattern: str) -> Optional[str]:
    """
    Find the latest version of a model in the model directory.
    
    Parameters
    ----------
    model_dir : str
        Directory containing saved models
    model_name_pattern : str
        Pattern to match model names (e.g., 'rockfall_model')
        
    Returns
    -------
    Optional[str]
        Path to the latest model file, or None if not found
    """
    # List all model files
    models_df = list_saved_models(model_dir)
    
    if models_df.empty:
        return None
    
    # Filter models matching the pattern
    matching_models = models_df[models_df['filename'].str.contains(model_name_pattern)]
    
    if matching_models.empty:
        return None
    
    # Get the latest model
    latest_model = matching_models.iloc[0]
    
    return latest_model['path']

def create_model_info_file(model_dir: str, output_file: str = 'model_registry.csv') -> str:
    """
    Create a CSV file with information about all saved models.
    
    Parameters
    ----------
    model_dir : str
        Directory containing saved models
    output_file : str, optional
        Output CSV file name, by default 'model_registry.csv'
        
    Returns
    -------
    str
        Path to the created CSV file
    """
    models_df = list_saved_models(model_dir)
    
    if models_df.empty:
        logger.warning(f"No models found in {model_dir}")
        return None
    
    # Save to CSV
    output_path = os.path.join(model_dir, output_file)
    models_df.to_csv(output_path, index=False)
    
    logger.info(f"Model registry saved to {output_path}")
    
    return output_path