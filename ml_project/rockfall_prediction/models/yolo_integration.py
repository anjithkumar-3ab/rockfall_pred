"""
YOLOv8 integration module for rockfall detection.

This module provides functions to load and utilize YOLOv8 models for rockfall detection
in images and video data. YOLOv8 can be used to identify rockfall events or potential
hazardous areas from visual data.
"""

import os
import logging
from typing import Dict, List, Optional, Tuple, Union, Any
import numpy as np
from PIL import Image

# Import conditionally to handle environments without ultralytics
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False

logger = logging.getLogger(__name__)

def check_yolo_availability():
    """
    Check if YOLOv8 is available in the current environment.
    
    Returns
    -------
    bool
        True if YOLOv8 is available, False otherwise
    """
    if not YOLO_AVAILABLE:
        logger.warning("YOLOv8 (ultralytics) is not installed. Please install with: pip install ultralytics")
        return False
    return True

def load_yolo_model(model_path: str) -> Any:
    """
    Load a YOLOv8 model from the specified path.
    
    Parameters
    ----------
    model_path : str
        Path to the YOLOv8 model file
        
    Returns
    -------
    Any
        Loaded YOLOv8 model object
        
    Raises
    ------
    ImportError
        If YOLOv8 is not installed
    FileNotFoundError
        If the model file is not found
    """
    if not check_yolo_availability():
        raise ImportError("YOLOv8 is required but not installed")
    
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"YOLOv8 model not found at {model_path}")
    
    logger.info(f"Loading YOLOv8 model from {model_path}")
    model = YOLO(model_path)
    return model

def detect_rockfalls_in_image(
    model: Any,
    image_path: str,
    conf_threshold: float = 0.25,
    iou_threshold: float = 0.45,
    device: Optional[str] = None
) -> Tuple[List[Dict], Optional[np.ndarray]]:
    """
    Detect rockfalls in an image using YOLOv8.
    
    Parameters
    ----------
    model : Any
        Loaded YOLOv8 model
    image_path : str
        Path to the image file
    conf_threshold : float, optional
        Confidence threshold for detections, by default 0.25
    iou_threshold : float, optional
        IOU threshold for non-maximum suppression, by default 0.45
    device : Optional[str], optional
        Device to run inference on ('cpu', 'cuda', etc.), by default None
        
    Returns
    -------
    Tuple[List[Dict], Optional[np.ndarray]]
        Tuple containing list of detection results and annotated image
        Each detection result is a dictionary with:
        - 'box': [x1, y1, x2, y2] (coordinates)
        - 'confidence': float (detection confidence)
        - 'class_id': int (class ID)
        - 'class_name': str (class name)
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found at {image_path}")
    
    # Run inference
    results = model.predict(
        source=image_path,
        conf=conf_threshold,
        iou=iou_threshold,
        device=device
    )
    
    # Extract detection information
    detections = []
    for result in results:
        boxes = result.boxes.cpu().numpy()
        for i in range(len(boxes)):
            box = boxes.xyxy[i].tolist()  # [x1, y1, x2, y2]
            confidence = float(boxes.conf[i])
            class_id = int(boxes.cls[i])
            class_name = model.names[class_id]
            
            detections.append({
                'box': box,
                'confidence': confidence,
                'class_id': class_id,
                'class_name': class_name
            })
    
    # Get the annotated image
    annotated_image = results[0].plot() if len(results) > 0 else None
    
    return detections, annotated_image

def detect_rockfalls_in_video(
    model: Any,
    video_path: str,
    output_path: Optional[str] = None,
    conf_threshold: float = 0.25,
    iou_threshold: float = 0.45,
    device: Optional[str] = None,
    save_frames: bool = False
) -> List[List[Dict]]:
    """
    Detect rockfalls in video using YOLOv8.
    
    Parameters
    ----------
    model : Any
        Loaded YOLOv8 model
    video_path : str
        Path to the video file
    output_path : Optional[str], optional
        Path to save the annotated video, by default None
    conf_threshold : float, optional
        Confidence threshold for detections, by default 0.25
    iou_threshold : float, optional
        IOU threshold for non-maximum suppression, by default 0.45
    device : Optional[str], optional
        Device to run inference on ('cpu', 'cuda', etc.), by default None
    save_frames : bool, optional
        Whether to save annotated frames, by default False
        
    Returns
    -------
    List[List[Dict]]
        List of detection results for each frame
        Each detection is a dictionary with:
        - 'frame_idx': int (frame index)
        - 'box': [x1, y1, x2, y2] (coordinates)
        - 'confidence': float (detection confidence)
        - 'class_id': int (class ID)
        - 'class_name': str (class name)
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found at {video_path}")
    
    # Run inference
    results = model.predict(
        source=video_path,
        conf=conf_threshold,
        iou=iou_threshold,
        device=device,
        stream=True,
        save=output_path is not None,
        project=os.path.dirname(output_path) if output_path else None,
        name=os.path.basename(output_path).split('.')[0] if output_path else None
    )
    
    # Process results frame by frame
    all_detections = []
    for frame_idx, result in enumerate(results):
        frame_detections = []
        boxes = result.boxes.cpu().numpy()
        
        for i in range(len(boxes)):
            box = boxes.xyxy[i].tolist()  # [x1, y1, x2, y2]
            confidence = float(boxes.conf[i])
            class_id = int(boxes.cls[i])
            class_name = model.names[class_id]
            
            frame_detections.append({
                'frame_idx': frame_idx,
                'box': box,
                'confidence': confidence,
                'class_id': class_id,
                'class_name': class_name
            })
        
        all_detections.append(frame_detections)
        
        # Save annotated frame if requested
        if save_frames and output_path:
            frame_dir = os.path.join(
                os.path.dirname(output_path),
                'frames',
                os.path.basename(output_path).split('.')[0]
            )
            os.makedirs(frame_dir, exist_ok=True)
            frame_path = os.path.join(frame_dir, f"frame_{frame_idx:04d}.jpg")
            annotated_frame = result.plot()
            Image.fromarray(annotated_frame).save(frame_path)
    
    return all_detections

def analyze_rockfall_detections(
    detections: List[Dict],
    area_threshold: float = 100.0,
    confidence_threshold: float = 0.5
) -> Dict[str, Any]:
    """
    Analyze rockfall detections to extract insights.
    
    Parameters
    ----------
    detections : List[Dict]
        List of detection results from detect_rockfalls_in_image
    area_threshold : float, optional
        Minimum area to consider a significant rockfall, by default 100.0
    confidence_threshold : float, optional
        Minimum confidence to consider, by default 0.5
        
    Returns
    -------
    Dict[str, Any]
        Analysis results containing:
        - 'total_rockfalls': int (number of rockfalls)
        - 'significant_rockfalls': int (number of rockfalls above area threshold)
        - 'average_confidence': float (average confidence score)
        - 'max_rockfall_area': float (area of largest rockfall)
        - 'rockfall_sizes': List[float] (areas of all rockfalls)
        - 'risk_level': str (low, medium, high based on detections)
    """
    if not detections:
        return {
            'total_rockfalls': 0,
            'significant_rockfalls': 0,
            'average_confidence': 0.0,
            'max_rockfall_area': 0.0,
            'rockfall_sizes': [],
            'risk_level': 'low'
        }
    
    # Filter by confidence
    confident_detections = [d for d in detections if d['confidence'] >= confidence_threshold]
    
    # Calculate areas
    rockfall_areas = []
    for detection in confident_detections:
        box = detection['box']
        area = (box[2] - box[0]) * (box[3] - box[1])
        rockfall_areas.append(area)
    
    # Count significant rockfalls
    significant_rockfalls = sum(1 for area in rockfall_areas if area >= area_threshold)
    
    # Calculate average confidence
    avg_confidence = sum(d['confidence'] for d in confident_detections) / len(confident_detections) if confident_detections else 0
    
    # Get maximum rockfall area
    max_area = max(rockfall_areas) if rockfall_areas else 0
    
    # Determine risk level
    risk_level = 'low'
    if significant_rockfalls > 0:
        if significant_rockfalls >= 3 or max_area > 300:
            risk_level = 'high'
        else:
            risk_level = 'medium'
    
    return {
        'total_rockfalls': len(confident_detections),
        'significant_rockfalls': significant_rockfalls,
        'average_confidence': avg_confidence,
        'max_rockfall_area': max_area,
        'rockfall_sizes': rockfall_areas,
        'risk_level': risk_level
    }

def integrate_yolo_with_ml_models(
    yolo_results: Dict[str, Any],
    tabular_features: Dict[str, float]
) -> Dict[str, float]:
    """
    Integrate YOLOv8 visual detection results with tabular features
    for improved rockfall risk assessment.
    
    Parameters
    ----------
    yolo_results : Dict[str, Any]
        Results from analyze_rockfall_detections
    tabular_features : Dict[str, float]
        Dictionary of tabular features for ML models
        
    Returns
    -------
    Dict[str, float]
        Enhanced features with YOLOv8-derived features
    """
    # Create a copy of the features
    enhanced_features = tabular_features.copy()
    
    # Add YOLO-derived features
    enhanced_features['detected_rockfalls'] = yolo_results['total_rockfalls']
    enhanced_features['significant_rockfalls'] = yolo_results['significant_rockfalls']
    enhanced_features['max_rockfall_area'] = yolo_results['max_rockfall_area']
    enhanced_features['avg_detection_confidence'] = yolo_results['average_confidence']
    
    # Add risk level as a numeric feature
    risk_mapping = {'low': 0.0, 'medium': 0.5, 'high': 1.0}
    enhanced_features['visual_risk_level'] = risk_mapping.get(yolo_results['risk_level'], 0.0)
    
    return enhanced_features