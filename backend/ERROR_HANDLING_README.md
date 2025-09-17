# Rockfall Prediction Application - Error Handling Implementation

## Overview

This document summarizes the error handling mechanisms implemented in the rockfall prediction application, particularly focusing on the robust fallback mechanisms when ML models are unavailable or fail during prediction.

## Key Components

### 1. Individual Model Error Handling

Each ML model in the system has been enhanced with graceful error handling:

- **XGBoostModel**: Handles rockfall probability predictions from sensor data
- **RandomForestModel**: Specializes in landslide risk assessment
- **SVMModel**: Provides slope stability analysis and DEM visualization
- **YOLOModel**: Detects rockfall evidence in images

All models follow a consistent pattern:
1. Attempt to load model file during initialization
2. If loading fails, log error and set model attribute to None
3. Check for model availability before making predictions
4. Fall back to algorithmic mock predictions when models aren't available

### 2. Enhanced Ensemble Model

The ensemble model has been significantly improved to:

- Gracefully handle failures in any individual model
- Use fallback predictions when a model fails
- Adjust confidence levels based on which models are using real vs. fallback predictions
- Track and report which models are using fallback predictions
- Normalize prediction weights based on model availability and reliability

### 3. Schema Updates

The `RockfallPrediction` schema has been updated to include:
- `fallbackModels`: An optional field listing any models using fallback predictions
- Model type is now a string rather than a limited enum to allow for "(fallback)" and similar indicators

### 4. Testing Infrastructure

A comprehensive testing suite has been added:
- Unit tests for the ensemble model with simulated failures
- Tests verify that the system degrades gracefully when models fail
- Tests ensure confidence levels are appropriately reduced when using fallbacks

## Usage

### Running Tests

```
# Windows
run_tests.bat

# Linux/Mac
./run_tests.sh
```

### Starting the Server

```
# Windows
run_server.bat

# Linux/Mac
./run_server.sh
```

The server startup process now includes:
1. Installing requirements
2. Creating placeholder models if needed
3. Running model tests to verify functionality
4. Starting the FastAPI server

## Error Handling Flow

1. **Model Loading Phase**
   - Application attempts to load all models
   - Failed models are logged but don't prevent startup

2. **Prediction Phase**
   - Ensemble gets predictions from all available models
   - Failed models trigger fallback prediction algorithms
   - Results are combined with appropriate confidence adjustments

3. **Response Phase**
   - API returns combined prediction with metadata
   - Confidence level reflects model reliability
   - Fallback model list indicates which components used mock data

## Benefits

- **Robustness**: Application continues to function even when model files are missing
- **Transparency**: Clear indication when fallback predictions are being used
- **Graceful Degradation**: Quality of predictions degrades gracefully as models become unavailable
- **Realistic Fallbacks**: Mock predictions use domain knowledge to produce plausible values