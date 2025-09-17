"""
Demo script for the integrated rockfall prediction system.

This script demonstrates the full integration of traditional ML models (XGBoost, Random Forest, SVM)
with YOLOv8 visual detection and DEM-based 3D terrain analysis.
"""

import os
import sys
import logging
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from PIL import Image

# Add the project root to the Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

# Import the integrated service
from rockfall_prediction.services.integrated_service import IntegratedRockfallService
from rockfall_prediction.models.yolo_integration import check_yolo_availability

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def generate_sample_input_params():
    """
    Generate sample input parameters for rockfall prediction.
    
    Returns
    -------
    dict
        Dictionary of input parameters
    """
    return {
        # Geological parameters
        "slopeAngle": 65.0,
        "slopeHeight": 120.0,
        "rockMassRating": 55.0,
        "discontinuitySpacing": 0.8,
        "discontinuityOrientation": 45.0,
        "rockDensity": 2700.0,
        
        # Environmental parameters
        "rainfallIntensity": 80.0,
        "seismicActivity": 0.2,
        "temperatureVariation": 15.0,
        "weatheringDegree": 3.0,
        
        # Historical data
        "previousRockfalls": 4,
        "timeSinceLastEvent": 45.0,
        
        # Human factors
        "blastingActivity": True,
        "excavationNearby": False
    }

def generate_sample_dem_data():
    """
    Generate sample DEM data.
    
    Returns
    -------
    dict
        Dictionary containing DEM data
    """
    # Generate a simple synthetic terrain profile
    x = np.linspace(0, 100, 100)
    base_elevation = 500 + 50 * np.sin(x / 10)
    
    # Add some random variation
    np.random.seed(42)
    noise = np.random.normal(0, 1, size=base_elevation.shape)
    elevation = base_elevation + noise
    
    # Add a potential failure zone (small depression)
    failure_zone = np.exp(-0.05 * (x - 50)**2)
    elevation[40:60] -= 2 * failure_zone[40:60]
    
    # Create previous elevation (slightly higher to show erosion/movement)
    previous_elevation = elevation.copy()
    previous_elevation[40:60] += 0.5 * failure_zone[40:60]
    
    return {
        "elevation_values": elevation.tolist(),
        "previous_elevation": previous_elevation.tolist(),
        "resolution": 1.0,  # 1 meter per pixel
        "x_origin": 0.0,
        "y_origin": 0.0,
        "area": 1000.0,  # 1000 m²
        "acquisition_date": datetime.now().isoformat()
    }

def find_sample_image():
    """
    Find a sample image for testing.
    
    Returns
    -------
    str or None
        Path to sample image if found, otherwise None
    """
    # Look in common locations for sample images
    search_dirs = [
        os.path.join(project_root, "data", "samples"),
        os.path.join(project_root, "data", "images"),
        os.path.join(project_root, "samples"),
        os.path.join(project_root, "tests", "data")
    ]
    
    # Try to find a suitable image
    for directory in search_dirs:
        if os.path.exists(directory):
            for file in os.listdir(directory):
                if file.lower().endswith(('.jpg', '.jpeg', '.png')) and 'rockfall' in file.lower():
                    return os.path.join(directory, file)
    
    # If no specific rockfall image found, return any image
    for directory in search_dirs:
        if os.path.exists(directory):
            for file in os.listdir(directory):
                if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                    return os.path.join(directory, file)
    
    return None

def create_synthetic_rockfall_image():
    """
    Create a synthetic image with simulated rockfall features.
    
    Returns
    -------
    str
        Path to the generated image
    """
    # Create a new image
    img_size = (800, 600)
    background_color = (120, 150, 100)  # Greenish background
    rock_color = (100, 100, 100)  # Gray rocks
    
    # Create an RGB image
    img = Image.new('RGB', img_size, background_color)
    pixels = img.load()
    
    # Draw a slope
    for y in range(img_size[1]):
        for x in range(int(img_size[0] * 0.3), int(img_size[0] * 0.7)):
            # Create a gradient from bottom to top
            gradient = int(y / img_size[1] * 50)
            rock_shade = (
                rock_color[0] - gradient,
                rock_color[1] - gradient,
                rock_color[2] - gradient
            )
            pixels[x, y] = rock_shade
    
    # Add some "rocks" (circles)
    import random
    from PIL import ImageDraw
    
    draw = ImageDraw.Draw(img)
    
    # Add larger rocks at the bottom of the slope
    for _ in range(20):
        x = random.randint(int(img_size[0] * 0.3) - 50, int(img_size[0] * 0.7) + 50)
        y = random.randint(int(img_size[1] * 0.6), img_size[1])
        size = random.randint(5, 20)
        rock_shade = (
            rock_color[0] + random.randint(-20, 20),
            rock_color[1] + random.randint(-20, 20),
            rock_color[2] + random.randint(-20, 20)
        )
        draw.ellipse((x - size, y - size, x + size, y + size), fill=rock_shade)
    
    # Add a few rocks mid-slope (simulating active rockfall)
    for _ in range(5):
        x = random.randint(int(img_size[0] * 0.35), int(img_size[0] * 0.65))
        y = random.randint(int(img_size[1] * 0.3), int(img_size[1] * 0.6))
        size = random.randint(3, 10)
        rock_shade = (
            rock_color[0] + random.randint(-10, 10),
            rock_color[1] + random.randint(-10, 10),
            rock_color[2] + random.randint(-10, 10)
        )
        draw.ellipse((x - size, y - size, x + size, y + size), fill=rock_shade)
    
    # Save the image
    os.makedirs(os.path.join(project_root, "data", "samples"), exist_ok=True)
    output_path = os.path.join(project_root, "data", "samples", "synthetic_rockfall.jpg")
    img.save(output_path)
    
    return output_path

def run_demo():
    """
    Run the integrated rockfall prediction demo.
    """
    logger.info("Starting integrated rockfall prediction demo")
    
    # Initialize service
    service = IntegratedRockfallService()
    
    # Generate sample input data
    input_params = generate_sample_input_params()
    dem_data = generate_sample_dem_data()
    
    # Get or create sample image
    image_path = find_sample_image()
    if not image_path:
        logger.info("No sample image found, creating synthetic image")
        image_path = create_synthetic_rockfall_image()
    
    logger.info(f"Using image: {image_path}")
    
    # Check if YOLO is available
    yolo_available = check_yolo_availability()
    if not yolo_available:
        logger.warning("YOLOv8 is not available. Install with: pip install ultralytics")
    
    # Load image data
    with open(image_path, 'rb') as f:
        image_data = f.read()
    
    # Make prediction
    logger.info("Making integrated prediction")
    result = service.predict(
        input_params=input_params,
        image_data=image_data,
        dem_data=dem_data
    )
    
    # Display results
    logger.info(f"Prediction ID: {result['id']}")
    logger.info(f"Probability of Failure: {result['prediction']['probabilityOfFailure']:.2f}")
    logger.info(f"Severity Level: {result['prediction']['severityLevel']}")
    logger.info(f"Warning Status: {result['prediction']['warningStatus']}")
    logger.info("Recommendations:")
    for rec in result['prediction']['recommendedActions']:
        logger.info(f"  - {rec}")
    
    # Save results to file
    output_dir = os.path.join(project_root, "outputs")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"demo_result_{result['id']}.json")
    
    with open(output_path, 'w') as f:
        json.dump(result, f, indent=2)
    
    logger.info(f"Results saved to {output_path}")
    
    # Check for visualizations
    if 'visualDetection' in result['prediction']:
        logger.info("Visual detection results available")
        logger.info(f"Detection count: {result['prediction']['visualDetection']['detectionCount']}")
        logger.info(f"Visual risk level: {result['prediction']['visualDetection']['visualRiskLevel']}")
    
    if 'demAnalysis' in result['prediction']:
        logger.info("DEM analysis results available")
        logger.info(f"Roughness index: {result['prediction']['demAnalysis']['roughnessIndex']:.2f}")
        logger.info(f"Volume estimate: {result['prediction']['demAnalysis']['volumeEstimate']:.2f} m³")
        logger.info(f"Stability score: {result['prediction']['demAnalysis']['stabilityScore']:.2f}")
    
    # Get historical data
    logger.info("Retrieving historical data")
    history = service.get_historical_data(limit=5)
    logger.info(f"Found {history['total']} historical predictions")
    
    return result

if __name__ == "__main__":
    logger.info("Starting rockfall prediction integration demo")
    result = run_demo()
    logger.info("Demo complete")