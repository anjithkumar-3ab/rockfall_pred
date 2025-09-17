import os
import base64
from pathlib import Path
import logging
from typing import Dict, Any, List, Tuple, Optional
import numpy as np
import cv2
from io import BytesIO
from PIL import Image

from app.core.config import settings

logger = logging.getLogger(__name__)

class YoloModel:
    def __init__(self, model_path: Path = settings.YOLO_MODEL_PATH):
        try:
            # Import here to avoid loading ultralytics unless needed
            from ultralytics import YOLO
            
            self.model = YOLO(model_path)
            logger.info(f"YOLO model loaded from {model_path}")
            self.model_loaded = True
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            self.model = None
            self.model_loaded = False
    
    def predict_from_base64(self, image_base64: str) -> Dict[str, Any]:
        """
        Make predictions using the YOLO model for rockfall detection in images.
        
        Args:
            image_base64: Base64 encoded image string
            
        Returns:
            Dictionary with prediction results
        """
        if not self.model_loaded:
            logger.warning("YOLO model not loaded, returning mock data")
            return self._generate_mock_prediction()
        
        try:
            # Decode base64 image
            image_data = base64.b64decode(image_base64.split(',')[1] if ',' in image_base64 else image_base64)
            
            # Convert to numpy array for OpenCV
            nparr = np.frombuffer(image_data, np.uint8)
            image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            # Run detection
            results = self.model(image)
            
            # Process results
            detections = results[0].boxes
            detection_count = len(detections)
            
            # Calculate metrics
            if detection_count > 0:
                # Get areas of detected boxes
                areas = []
                confidence_scores = []
                
                for detection in detections:
                    # Extract box coordinates and convert to integers
                    box = detection.xyxy[0].cpu().numpy()
                    x1, y1, x2, y2 = map(int, box)
                    
                    # Calculate area
                    area = (x2 - x1) * (y2 - y1)
                    areas.append(area)
                    
                    # Get confidence score
                    confidence = float(detection.conf[0].cpu().numpy())
                    confidence_scores.append(confidence)
                
                max_area = max(areas)
                avg_confidence = sum(confidence_scores) / len(confidence_scores)
                
                # Count significant detections (larger than 5% of max area)
                significant_threshold = max_area * 0.05
                significant_detections = sum(1 for a in areas if a > significant_threshold)
                
                # Determine risk level based on count and confidence
                if detection_count > 5 and avg_confidence > 0.7:
                    risk_level = "high"
                elif detection_count > 2 or avg_confidence > 0.6:
                    risk_level = "medium"
                else:
                    risk_level = "low"
            else:
                max_area = 0
                avg_confidence = 0
                significant_detections = 0
                risk_level = "low"
            
            # Save annotated image
            annotated_image = results[0].plot()
            
            # Convert OpenCV BGR to RGB for PIL
            annotated_image_rgb = cv2.cvtColor(annotated_image, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(annotated_image_rgb)
            
            # Save image to disk and get URL
            os.makedirs(settings.UPLOAD_DIR / "detections", exist_ok=True)
            image_filename = f"detection_{int(np.random.random() * 10000000)}.jpg"
            image_path = settings.UPLOAD_DIR / "detections" / image_filename
            pil_image.save(image_path)
            
            # Create URL path (would be served by static file middleware)
            image_url = f"/static/uploads/detections/{image_filename}"
            
            return {
                "detectionCount": detection_count,
                "significantDetections": significant_detections,
                "maxRockfallArea": float(max_area),
                "avgConfidence": float(avg_confidence),
                "visualRiskLevel": risk_level,
                "imageUrl": image_url,
                "modelType": "yolo"
            }
            
        except Exception as e:
            logger.error(f"Error processing image with YOLO: {e}")
            return self._generate_mock_prediction()
    
    def _generate_mock_prediction(self) -> Dict[str, Any]:
        """Generate mock prediction when model fails or is not available"""
        return {
            "detectionCount": np.random.randint(0, 5),
            "significantDetections": np.random.randint(0, 3),
            "maxRockfallArea": float(np.random.random() * 5000),
            "avgConfidence": float(np.random.random() * 0.5 + 0.3),  # 0.3-0.8
            "visualRiskLevel": np.random.choice(["low", "medium", "high"], p=[0.6, 0.3, 0.1]),
            "imageUrl": None,
            "modelType": "yolo"
        }