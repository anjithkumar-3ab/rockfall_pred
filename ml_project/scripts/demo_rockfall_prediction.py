"""
Rockfall prediction demonstration script.

This script demonstrates the complete workflow for training, evaluating, saving,
and using a rockfall prediction model.
"""

import os
import sys
import logging
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
import xgboost as xgb

# Add the project root to the Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

# Import the rockfall prediction modules
from rockfall_prediction.data.loader import load_csv_data, clean_data
from rockfall_prediction.features.engineer import create_interaction_terms
from rockfall_prediction.models.training import train_xgboost_model
from rockfall_prediction.models.evaluation import evaluate_classification_model, plot_learning_curve
from rockfall_prediction.models.persistence import save_model_pipeline, load_model_pipeline
from rockfall_prediction.models.prediction import predict_rockfall_risk
from rockfall_prediction.services.api_integration import RockfallPredictionService, format_prediction_for_frontend

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def generate_synthetic_data(n_samples: int = 1000, random_state: int = 42) -> pd.DataFrame:
    """
    Generate synthetic rockfall data for demonstration purposes.
    
    Parameters
    ----------
    n_samples : int, optional
        Number of samples to generate, by default 1000
    random_state : int, optional
        Random seed for reproducibility, by default 42
        
    Returns
    -------
    pd.DataFrame
        DataFrame with synthetic rockfall data
    """
    np.random.seed(random_state)
    
    # Generate features
    data = {
        # Geological parameters
        "slope_angle": np.random.uniform(20, 70, n_samples),
        "rock_mass_rating": np.random.uniform(30, 90, n_samples),
        "discontinuity_density": np.random.uniform(0.5, 15, n_samples),
        "weathering_grade": np.random.uniform(1, 5, n_samples),
        
        # Environmental parameters
        "rainfall_mm": np.random.uniform(0, 200, n_samples),
        "temperature_delta": np.random.uniform(0, 25, n_samples),
        "freeze_thaw_cycles": np.random.uniform(0, 10, n_samples),
        "seismic_activity": np.random.uniform(0, 5, n_samples),
        
        # Historical data
        "previous_rockfalls": np.random.uniform(0, 5, n_samples),
        "previous_rainfall_events": np.random.uniform(0, 10, n_samples),
        "maintenance_frequency": np.random.uniform(0, 5, n_samples),
        
        # Human factors
        "excavation_activity": np.random.choice([0, 1], n_samples),
        "traffic_vibration": np.random.uniform(1, 5, n_samples),
        "drainage_quality": np.random.uniform(1, 5, n_samples)
    }
    
    # Create a DataFrame
    df = pd.DataFrame(data)
    
    # Generate target variable (rockfall risk) based on features
    # Higher slope angle, discontinuity density, rainfall, and freeze-thaw cycles increase risk
    # Higher rock mass rating and drainage quality decrease risk
    risk_score = (
        0.03 * df["slope_angle"] +
        0.02 * df["discontinuity_density"] +
        0.01 * df["rainfall_mm"] +
        0.05 * df["freeze_thaw_cycles"] +
        0.2 * df["previous_rockfalls"] +
        0.1 * df["seismic_activity"] +
        0.1 * df["excavation_activity"] +
        0.05 * df["traffic_vibration"] -
        0.02 * df["rock_mass_rating"] -
        0.05 * df["drainage_quality"] +
        np.random.normal(0, 0.1, n_samples)
    )
    
    # Normalize to 0-1 range
    risk_score = (risk_score - risk_score.min()) / (risk_score.max() - risk_score.min())
    
    # Add to DataFrame
    df["rockfall_risk"] = risk_score
    
    # Add a binary target for classification
    df["rockfall_occurred"] = (risk_score > 0.5).astype(int)
    
    return df

def train_and_evaluate_model():
    """
    Train and evaluate a rockfall prediction model.
    """
    logger.info("Generating synthetic data for demonstration...")
    df = generate_synthetic_data(n_samples=1000)
    
    # Save the synthetic data to a CSV file
    os.makedirs("data", exist_ok=True)
    df.to_csv("data/synthetic_rockfall_data.csv", index=False)
    logger.info("Synthetic data saved to data/synthetic_rockfall_data.csv")
    
    # Split the data into features and target
    X = df.drop(["rockfall_risk", "rockfall_occurred"], axis=1)
    y = df["rockfall_occurred"]
    
    # Split the data into training and test sets
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    logger.info(f"Training data shape: {X_train.shape}")
    logger.info(f"Test data shape: {X_test.shape}")
    
    # Create a preprocessing pipeline
    numerical_features = X.columns.tolist()
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', Pipeline([
                ('imputer', SimpleImputer(strategy='median')),
                ('scaler', StandardScaler())
            ]), numerical_features)
        ]
    )
    
    # Create feature interactions
    X_train_processed = preprocessor.fit_transform(X_train)
    X_test_processed = preprocessor.transform(X_test)
    
    logger.info("Training XGBoost model...")
    
    # Train an XGBoost model
    xgb_params = {
        'n_estimators': 100,
        'max_depth': 4,
        'learning_rate': 0.1,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'objective': 'binary:logistic',
        'random_state': 42
    }
    
    model = xgb.XGBClassifier(**xgb_params)
    model.fit(X_train_processed, y_train)
    
    # Evaluate the model
    logger.info("Evaluating model...")
    eval_results = evaluate_classification_model(model, X_test_processed, y_test)
    
    for metric, value in eval_results.items():
        if isinstance(value, (int, float)):
            logger.info(f"{metric}: {value:.4f}")
    
    # Plot the learning curve
    plt.figure(figsize=(10, 6))
    plot_learning_curve(
        model, X_train_processed, y_train,
        cv=5, n_jobs=-1, train_sizes=np.linspace(0.1, 1.0, 10)
    )
    
    # Save the plot
    os.makedirs("outputs", exist_ok=True)
    plt.savefig("outputs/learning_curve.png")
    logger.info("Learning curve saved to outputs/learning_curve.png")
    
    # Create model directory if it doesn't exist
    os.makedirs("models", exist_ok=True)
    
    # Save the model pipeline
    logger.info("Saving model pipeline...")
    pipeline_path = save_model_pipeline(
        model=model,
        preprocessor=preprocessor,
        feature_names=X.columns.tolist(),
        target_names=["rockfall_occurred"],
        model_dir="models",
        model_name="rockfall_model",
        metadata={
            'accuracy': eval_results['accuracy'],
            'f1_score': eval_results['f1_score'],
            'precision': eval_results['precision'],
            'recall': eval_results['recall'],
            'data_size': len(X),
            'description': 'Rockfall prediction model trained on synthetic data'
        },
        additional_artifacts={
            'feature_importance': dict(zip(X.columns, model.feature_importances_))
        }
    )
    
    logger.info(f"Model pipeline saved to {pipeline_path}")
    
    # Load the model pipeline
    logger.info("Loading model pipeline...")
    pipeline = load_model_pipeline(pipeline_path)
    
    # Make predictions on the test set
    logger.info("Making predictions...")
    
    # Select a sample for prediction
    sample_data = X_test.iloc[[0]]
    
    predictions, explanation = predict_rockfall_risk(
        data=sample_data,
        model_pipeline=pipeline,
        return_probability=True,
        explanation=True
    )
    
    logger.info(f"Sample data: {sample_data.to_dict(orient='records')[0]}")
    logger.info(f"Predicted risk: {predictions[0]:.4f}")
    
    # Create a prediction service
    logger.info("Testing prediction service...")
    service = RockfallPredictionService(model_dir="models")
    
    # Make a prediction using the service
    service_prediction = service.predict(sample_data)
    
    # Format the prediction for frontend
    formatted_prediction = format_prediction_for_frontend(service_prediction)
    
    logger.info(f"Formatted prediction: {formatted_prediction}")
    
    # Save formatted prediction to file
    import json
    with open("outputs/prediction_example.json", "w") as f:
        json.dump(formatted_prediction, f, indent=2)
    
    logger.info("Formatted prediction saved to outputs/prediction_example.json")
    
    return formatted_prediction

if __name__ == "__main__":
    logger.info("Starting rockfall prediction demonstration")
    train_and_evaluate_model()
    logger.info("Demonstration complete")