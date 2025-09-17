"""
Unit tests for model persistence and prediction modules.

This module contains unit tests for the model persistence and prediction
functionality of the rockfall prediction pipeline.
"""

import os
import unittest
import tempfile
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

# Add the project root to the Python path
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import the modules to test
from rockfall_prediction.models.persistence import (
    save_model, load_model, save_model_pipeline, 
    load_model_pipeline, list_saved_models
)
from rockfall_prediction.models.prediction import (
    validate_prediction_input, predict_rockfall_risk, 
    generate_prediction_explanation
)

class TestModelPersistence(unittest.TestCase):
    """Test cases for model persistence module."""
    
    def setUp(self):
        """Set up test environment."""
        # Create a temporary directory for models
        self.test_dir = tempfile.mkdtemp()
        
        # Create a simple model
        self.model = RandomForestClassifier(n_estimators=10, random_state=42)
        
        # Create sample data
        np.random.seed(42)
        X = np.random.rand(100, 5)
        y = (X.sum(axis=1) > 2.5).astype(int)
        
        # Train the model
        self.model.fit(X, y)
        
        # Create a preprocessor
        self.preprocessor = ColumnTransformer(
            transformers=[
                ('scaler', StandardScaler(), list(range(5)))
            ]
        )
        self.preprocessor.fit(X)
        
        # Store feature names
        self.feature_names = ['feature1', 'feature2', 'feature3', 'feature4', 'feature5']
    
    def tearDown(self):
        """Clean up test environment."""
        # Remove test directory
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_save_load_model(self):
        """Test saving and loading a model."""
        # Save model
        model_path = save_model(
            model=self.model,
            model_dir=self.test_dir,
            model_name="test_model",
            metadata={"test": True}
        )
        
        # Verify file exists
        self.assertTrue(os.path.exists(model_path))
        
        # Load model
        loaded_model, metadata = load_model(model_path)
        
        # Check metadata
        self.assertEqual(metadata["test"], True)
        
        # Check model type
        self.assertEqual(type(loaded_model), type(self.model))
    
    def test_save_load_pipeline(self):
        """Test saving and loading a model pipeline."""
        # Save pipeline
        pipeline_path = save_model_pipeline(
            model=self.model,
            preprocessor=self.preprocessor,
            feature_names=self.feature_names,
            model_dir=self.test_dir,
            model_name="test_pipeline"
        )
        
        # Verify file exists
        self.assertTrue(os.path.exists(pipeline_path))
        
        # Load pipeline
        pipeline = load_model_pipeline(pipeline_path)
        
        # Check pipeline components
        self.assertEqual(type(pipeline['model']), type(self.model))
        self.assertEqual(type(pipeline['preprocessor']), type(self.preprocessor))
        self.assertEqual(pipeline['feature_names'], self.feature_names)
    
    def test_list_saved_models(self):
        """Test listing saved models."""
        # Save multiple models
        save_model(
            model=self.model,
            model_dir=self.test_dir,
            model_name="model1"
        )
        
        save_model(
            model=self.model,
            model_dir=self.test_dir,
            model_name="model2"
        )
        
        # List models
        models_df = list_saved_models(self.test_dir)
        
        # Check if both models are listed
        self.assertEqual(len(models_df), 2)
        
        # Check model filenames
        filenames = models_df['filename'].tolist()
        self.assertTrue('model1.joblib' in filenames)
        self.assertTrue('model2.joblib' in filenames)

class TestModelPrediction(unittest.TestCase):
    """Test cases for model prediction module."""
    
    def setUp(self):
        """Set up test environment."""
        # Create a temporary directory for models
        self.test_dir = tempfile.mkdtemp()
        
        # Create sample data
        np.random.seed(42)
        self.X = pd.DataFrame(
            np.random.rand(100, 5),
            columns=['feature1', 'feature2', 'feature3', 'feature4', 'feature5']
        )
        self.y = (self.X.sum(axis=1) > 2.5).astype(int)
        
        # Create and train a model
        self.model = RandomForestClassifier(n_estimators=10, random_state=42)
        self.model.fit(self.X, self.y)
        
        # Create a preprocessor
        self.preprocessor = ColumnTransformer(
            transformers=[
                ('scaler', StandardScaler(), self.X.columns.tolist())
            ]
        )
        self.preprocessor.fit(self.X)
        
        # Save the model pipeline
        self.pipeline_path = save_model_pipeline(
            model=self.model,
            preprocessor=self.preprocessor,
            feature_names=self.X.columns.tolist(),
            model_dir=self.test_dir,
            model_name="test_pipeline"
        )
        
        # Load the pipeline
        self.pipeline = load_model_pipeline(self.pipeline_path)
    
    def tearDown(self):
        """Clean up test environment."""
        # Remove test directory
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_validate_prediction_input(self):
        """Test input validation for prediction."""
        # Valid input
        valid_input = self.X.iloc[:5].copy()
        validated = validate_prediction_input(valid_input, self.X.columns.tolist())
        self.assertEqual(validated.shape, (5, 5))
        
        # Input with missing features
        invalid_input = self.X.iloc[:5, :3].copy()
        with self.assertRaises(Exception):
            validate_prediction_input(invalid_input, self.X.columns.tolist())
        
        # Input with extra features
        extra_input = self.X.iloc[:5].copy()
        extra_input['extra'] = 1.0
        validated = validate_prediction_input(extra_input, self.X.columns.tolist())
        self.assertEqual(validated.shape, (5, 5))
        self.assertFalse('extra' in validated.columns)
    
    def test_predict_rockfall_risk(self):
        """Test rockfall risk prediction."""
        # Make predictions
        test_data = self.X.iloc[:5].copy()
        predictions, explanation = predict_rockfall_risk(
            data=test_data,
            model_pipeline=self.pipeline,
            return_probability=True,
            explanation=True
        )
        
        # Check prediction shape
        self.assertEqual(len(predictions), 5)
        
        # Check explanation
        self.assertIsNotNone(explanation)
        self.assertTrue('feature_importance' in explanation)
    
    def test_generate_prediction_explanation(self):
        """Test prediction explanation generation."""
        # Process test data
        test_data = self.X.iloc[:1].copy()
        X_processed = self.preprocessor.transform(test_data)
        
        # Generate explanation
        explanation = generate_prediction_explanation(
            model=self.model,
            X_processed=X_processed,
            raw_data=test_data,
            feature_names=self.X.columns.tolist(),
            model_pipeline={'model_type': 'RandomForestClassifier'}
        )
        
        # Check explanation structure
        self.assertTrue('feature_importance' in explanation)
        self.assertTrue('prediction_factors' in explanation)
        self.assertTrue('model_info' in explanation)
        
        # Check model info
        self.assertEqual(explanation['model_info']['model_type'], 'RandomForestClassifier')

if __name__ == "__main__":
    unittest.main()