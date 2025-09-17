"""
API service for integrated rockfall prediction.

This module provides an API service that integrates multiple models for rockfall prediction,
including traditional ML models, YOLOv8 for visual analysis, and DEM-based 3D terrain analysis.
"""

import os
import logging
import time
import json
import tempfile
import base64
from typing import Dict, List, Optional, Union, Any
from datetime import datetime
import pandas as pd
import numpy as np

from rockfall_prediction.models.model_integration import IntegratedRockfallModel
from rockfall_prediction.services.api_integration import format_prediction_for_frontend

logger = logging.getLogger(__name__)

class IntegratedRockfallService:
    """
    Service for integrated rockfall prediction API endpoints.
    """
    
    def __init__(
        self,
        ml_model_path: Optional[str] = None,
        yolo_model_path: Optional[str] = None,
        dem_model_path: Optional[str] = None,
        use_ensemble: bool = True,
        storage_dir: Optional[str] = None
    ):
        """
        Initialize the integrated rockfall service.
        
        Parameters
        ----------
        ml_model_path : Optional[str], optional
            Path to the traditional ML model, by default None
        yolo_model_path : Optional[str], optional
            Path to the YOLOv8 model, by default None
        dem_model_path : Optional[str], optional
            Path to the DEM analysis model, by default None
        use_ensemble : bool, optional
            Whether to use ensemble of multiple models, by default True
        storage_dir : Optional[str], optional
            Directory to store prediction results and uploaded files, by default None
        """
        # Set default paths if not provided
        if ml_model_path is None:
            ml_model_path = self._find_default_model("ml_model")
        
        if yolo_model_path is None:
            yolo_model_path = self._find_default_model("yolo_model")
        
        if dem_model_path is None:
            dem_model_path = self._find_default_model("dem_model")
            
        # Initialize the integrated model
        self.model = IntegratedRockfallModel(
            ml_model_path=ml_model_path,
            yolo_model_path=yolo_model_path,
            dem_model_path=dem_model_path,
            use_ensemble=use_ensemble
        )
        
        # Set up storage directory
        self.storage_dir = storage_dir
        if self.storage_dir is None:
            self.storage_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "predictions")
        
        # Create storage directory if it doesn't exist
        os.makedirs(self.storage_dir, exist_ok=True)
        
        # Create subdirectories for images and DEMs
        os.makedirs(os.path.join(self.storage_dir, "images"), exist_ok=True)
        os.makedirs(os.path.join(self.storage_dir, "dem_data"), exist_ok=True)
        
        # Initialize prediction history
        self.prediction_history = self._load_prediction_history()
        
    def _find_default_model(self, model_type: str) -> Optional[str]:
        """
        Find default model path based on type.
        
        Parameters
        ----------
        model_type : str
            Type of model to find
            
        Returns
        -------
        Optional[str]
            Path to the model if found, otherwise None
        """
        # Define common locations to search for models
        search_dirs = [
            os.path.join(os.path.dirname(__file__), "..", "..", "models"),
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "models"),
            os.path.join(os.path.dirname(__file__), "..", "..", "data", "models"),
            "models"
        ]
        
        # Define file patterns to search for each model type
        patterns = {
            "ml_model": ["rockfall_model.joblib", "xgboost_rockfall.joblib", "random_forest_rockfall.joblib", "svm_rockfall.joblib"],
            "yolo_model": ["yolov8n.pt", "yolov8s.pt", "yolov8_rockfall.pt", "rockfall_detector.pt"],
            "dem_model": ["dem_analyzer.joblib", "dem_model.joblib", "terrain_analyzer.joblib"]
        }
        
        # Search for model files
        for directory in search_dirs:
            if os.path.exists(directory):
                for pattern in patterns.get(model_type, []):
                    model_path = os.path.join(directory, pattern)
                    if os.path.exists(model_path):
                        logger.info(f"Found default {model_type} at {model_path}")
                        return model_path
        
        logger.warning(f"No default {model_type} found")
        return None
    
    def _load_prediction_history(self) -> List[Dict]:
        """
        Load prediction history from storage.
        
        Returns
        -------
        List[Dict]
            List of previous predictions
        """
        history_path = os.path.join(self.storage_dir, "prediction_history.json")
        
        if os.path.exists(history_path):
            try:
                with open(history_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Failed to load prediction history: {e}")
                return []
        else:
            return []
    
    def _save_prediction_history(self):
        """
        Save prediction history to storage.
        """
        history_path = os.path.join(self.storage_dir, "prediction_history.json")
        
        try:
            with open(history_path, 'w') as f:
                json.dump(self.prediction_history, f)
        except Exception as e:
            logger.error(f"Failed to save prediction history: {e}")
    
    def predict(
        self,
        input_params: Dict,
        image_data: Optional[Union[str, bytes]] = None,
        dem_data: Optional[Dict] = None,
        save_results: bool = True
    ) -> Dict:
        """
        Make a prediction using the integrated model.
        
        Parameters
        ----------
        input_params : Dict
            Dictionary of input parameters for the prediction
        image_data : Optional[Union[str, bytes]], optional
            Base64 encoded image data or raw bytes, by default None
        dem_data : Optional[Dict], optional
            DEM data for 3D terrain analysis, by default None
        save_results : bool, optional
            Whether to save the results to storage, by default True
            
        Returns
        -------
        Dict
            Prediction results including risk assessment and recommendations
        """
        start_time = time.time()
        logger.info("Starting integrated rockfall prediction")
        
        # Convert input parameters to DataFrame for ML model
        input_df = pd.DataFrame([input_params])
        
        # Process image if provided
        image_path = None
        if image_data:
            try:
                # Handle base64 encoded images
                if isinstance(image_data, str) and image_data.startswith('data:image'):
                    # Extract the base64 data after the comma
                    base64_data = image_data.split(',', 1)[1]
                    image_bytes = base64.b64decode(base64_data)
                else:
                    # Use raw bytes
                    image_bytes = image_data if isinstance(image_data, bytes) else image_data.encode('utf-8')
                
                # Generate a filename and save the image
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                image_filename = f"rockfall_image_{timestamp}.jpg"
                image_path = os.path.join(self.storage_dir, "images", image_filename)
                
                with open(image_path, 'wb') as f:
                    f.write(image_bytes)
                
                logger.info(f"Saved image to {image_path}")
            except Exception as e:
                logger.error(f"Failed to process image data: {e}")
                image_path = None
        
        # Make prediction
        prediction_results, annotated_image = self.model.predict(
            tabular_data=input_df,
            image_path=image_path,
            dem_data=dem_data,
            return_visual_output=True
        )
        
        # Save annotated image if available
        if annotated_image is not None and image_path is not None:
            try:
                from PIL import Image
                annotated_path = os.path.join(self.storage_dir, "images", f"annotated_{os.path.basename(image_path)}")
                Image.fromarray(annotated_image).save(annotated_path)
                
                # Update the image URL in the prediction results
                if 'visualDetection' in prediction_results:
                    rel_path = os.path.basename(annotated_path)
                    prediction_results['visualDetection']['imageUrl'] = f"/images/{rel_path}"
            except Exception as e:
                logger.error(f"Failed to save annotated image: {e}")
        
        # Add metadata
        prediction_id = f"pred_{int(time.time())}_{hash(str(input_params)) % 10000:04d}"
        prediction_time = datetime.now().isoformat()
        
        result = {
            "id": prediction_id,
            "date": prediction_time,
            "inputParams": input_params,
            "prediction": prediction_results,
            "processingTime": time.time() - start_time
        }
        
        # Save to history
        if save_results:
            self.prediction_history.append(result)
            self._save_prediction_history()
        
        logger.info(f"Prediction completed in {time.time() - start_time:.2f} seconds")
        return result
    
    def get_prediction_by_id(self, prediction_id: str) -> Optional[Dict]:
        """
        Get a prediction by ID.
        
        Parameters
        ----------
        prediction_id : str
            ID of the prediction to retrieve
            
        Returns
        -------
        Optional[Dict]
            Prediction results or None if not found
        """
        for prediction in self.prediction_history:
            if prediction.get("id") == prediction_id:
                return prediction
        return None
    
    def get_historical_data(
        self,
        limit: int = 10,
        offset: int = 0,
        filter_params: Optional[Dict] = None
    ) -> Dict:
        """
        Get historical prediction data.
        
        Parameters
        ----------
        limit : int, optional
            Maximum number of results to return, by default 10
        offset : int, optional
            Number of results to skip, by default 0
        filter_params : Optional[Dict], optional
            Filter parameters for the results, by default None
            
        Returns
        -------
        Dict
            Dictionary with predictions and metadata
        """
        # Apply filters if provided
        filtered_history = self.prediction_history
        if filter_params:
            # Example: filter by severity level
            if 'severityLevel' in filter_params:
                severity = filter_params['severityLevel']
                filtered_history = [
                    p for p in filtered_history
                    if p.get('prediction', {}).get('severityLevel') == severity
                ]
        
        # Sort by date (newest first)
        sorted_history = sorted(
            filtered_history,
            key=lambda p: p.get('date', ''),
            reverse=True
        )
        
        # Apply pagination
        paginated_history = sorted_history[offset:offset + limit]
        
        return {
            "total": len(sorted_history),
            "offset": offset,
            "limit": limit,
            "predictions": paginated_history
        }
    
    def clear_history(self) -> bool:
        """
        Clear prediction history.
        
        Returns
        -------
        bool
            True if successful, False otherwise
        """
        try:
            self.prediction_history = []
            self._save_prediction_history()
            return True
        except Exception as e:
            logger.error(f"Failed to clear prediction history: {e}")
            return False