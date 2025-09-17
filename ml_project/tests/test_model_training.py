"""
Unit tests for model training module.

This module contains unit tests for the model training functionality
of the rockfall prediction pipeline.
"""

import os
import unittest
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split

# Add the project root to the Python path
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import the modules to test
from rockfall_prediction.models.training import (
    train_xgboost_model, train_random_forest_model, train_svm_model
)

class TestModelTraining(unittest.TestCase):
    """Test cases for model training module."""
    
    def setUp(self):
        """Set up test environment."""
        # Create synthetic data for testing
        np.random.seed(42)
        n_samples = 100
        
        # Generate features
        self.X = pd.DataFrame({
            'feature1': np.random.normal(0, 1, n_samples),
            'feature2': np.random.normal(0, 1, n_samples),
            'feature3': np.random.normal(0, 1, n_samples)
        })
        
        # Generate target - binary classification
        linear_combination = (
            0.5 * self.X['feature1'] + 
            0.3 * self.X['feature2'] - 
            0.2 * self.X['feature3']
        )
        self.y_binary = (linear_combination > 0).astype(int)
        
        # Generate target - regression
        self.y_regression = linear_combination + np.random.normal(0, 0.1, n_samples)
        
        # Split the data
        self.X_train, self.X_test, self.y_train_binary, self.y_test_binary = train_test_split(
            self.X, self.y_binary, test_size=0.2, random_state=42
        )
        
        _, _, self.y_train_regression, self.y_test_regression = train_test_split(
            self.X, self.y_regression, test_size=0.2, random_state=42
        )
    
    def test_train_xgboost_model_classification(self):
        """Test training XGBoost model for classification."""
        # Train with minimal parameters
        model, metrics = train_xgboost_model(
            self.X_train, self.y_train_binary, 
            self.X_test, self.y_test_binary,
            task='classification'
        )
        
        # Check if model was trained
        self.assertIsNotNone(model)
        
        # Check if metrics were calculated
        self.assertIn('accuracy', metrics)
        self.assertIn('f1_score', metrics)
        
        # Check model predictions
        y_pred = model.predict(self.X_test)
        self.assertEqual(len(y_pred), len(self.y_test_binary))
    
    def test_train_xgboost_model_regression(self):
        """Test training XGBoost model for regression."""
        # Train with minimal parameters
        model, metrics = train_xgboost_model(
            self.X_train, self.y_train_regression, 
            self.X_test, self.y_test_regression,
            task='regression'
        )
        
        # Check if model was trained
        self.assertIsNotNone(model)
        
        # Check if metrics were calculated
        self.assertIn('r2_score', metrics)
        self.assertIn('mse', metrics)
        
        # Check model predictions
        y_pred = model.predict(self.X_test)
        self.assertEqual(len(y_pred), len(self.y_test_regression))
    
    def test_train_random_forest_model(self):
        """Test training Random Forest model."""
        # Train with minimal parameters
        model, metrics = train_random_forest_model(
            self.X_train, self.y_train_binary, 
            self.X_test, self.y_test_binary
        )
        
        # Check if model was trained
        self.assertIsNotNone(model)
        
        # Check if metrics were calculated
        self.assertIn('accuracy', metrics)
        self.assertIn('f1_score', metrics)
        
        # Check model predictions
        y_pred = model.predict(self.X_test)
        self.assertEqual(len(y_pred), len(self.y_test_binary))
    
    def test_train_svm_model(self):
        """Test training SVM model."""
        # Train with minimal parameters
        model, metrics = train_svm_model(
            self.X_train, self.y_train_binary, 
            self.X_test, self.y_test_binary
        )
        
        # Check if model was trained
        self.assertIsNotNone(model)
        
        # Check if metrics were calculated
        self.assertIn('accuracy', metrics)
        
        # Check model predictions
        y_pred = model.predict(self.X_test)
        self.assertEqual(len(y_pred), len(self.y_test_binary))

if __name__ == "__main__":
    unittest.main()