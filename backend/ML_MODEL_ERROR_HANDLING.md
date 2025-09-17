# ML Model Error Handling Implementation

## Overview
This document outlines the error handling mechanisms implemented in the rockfall prediction application's ML models.

## Error Handling Strategy

We've implemented a comprehensive error handling strategy for the ML models:

1. **Graceful Model Loading**:
   - Each model attempts to load from its configured path
   - If loading fails, the model instance is created but with a `None` model attribute
   - Error messages are logged with details about why loading failed

2. **Mock Prediction Fallbacks**:
   - When a model is unavailable (`None`), we generate mock predictions
   - Mock predictions are based on input parameters to produce realistic values
   - Each model type has its own algorithm for generating appropriate mock data

3. **Model-specific Implementations**:
   - **XGBoost Model**: 
     - Sensor-based rockfall prediction
     - Mock algorithm considers slope risk, weather risk, historical risk, and human factors
   
   - **Random Forest Model**: 
     - Landslide probability prediction
     - Mock algorithm focuses on slope and water factors
   
   - **SVM Model**: 
     - Slope stability analysis and DEM (Digital Elevation Model)
     - Mock algorithm simulates elevation profiles and calculates stability metrics
   
   - **YOLO Model**: 
     - Image-based rockfall detection
     - Mock algorithm generates detection counts and confidence scores

4. **Ensemble Integration**:
   - The ensemble model combines all available models
   - If any model fails, the ensemble continues with the remaining models
   - Weighting is adjusted based on which models are available

## Testing Infrastructure

1. **Model Testing Script**: 
   - `test_models.py` verifies each model works with error handling
   - Tests individual models and the ensemble model
   - Reports model loading status and prediction outputs

2. **Placeholder Model Generator**:
   - `create_placeholder_models.py` creates basic trained models
   - Ensures consistent behavior even without real trained models
   - Creates the necessary directory structure

3. **Automated Testing in Server Scripts**:
   - Updated `run_server.bat` and `run_server.sh` to test models before starting
   - Creates placeholder models if needed

## API Integration

- Error handling is integrated into API endpoints
- All endpoints return structured responses with success/error information
- Frontend components are designed to handle potential errors

## Usage

To run the application with error handling:

1. Execute `run_server.bat` (Windows) or `run_server.sh` (Linux/Mac)
2. The script will:
   - Install required packages
   - Create placeholder models if needed
   - Run model tests to verify functionality
   - Start the FastAPI server

## Mock Data Generation Logic

Each model uses domain-specific knowledge to generate realistic mock predictions:

1. **XGBoost Mock Logic**:
   - Uses slope angle, height, rock mass rating, and weather conditions
   - Calculates risk factors for different aspects (slope, weather, history, human)
   - Combines factors with appropriate weights

2. **Random Forest Mock Logic**:
   - Focuses on landslide-specific parameters
   - Uses slope and water factors with appropriate weighting
   - Generates recommendations based on risk level

3. **SVM Mock Logic**:
   - Simulates slope stability analysis
   - Generates synthetic DEM profiles using sine waves and random noise
   - Calculates stability scores based on geological parameters

4. **YOLO Mock Logic**:
   - Generates random detection counts and confidence scores
   - Simulates visual risk level assessment

By implementing these error handling mechanisms, the application remains functional even when model files are missing or when models fail to load.