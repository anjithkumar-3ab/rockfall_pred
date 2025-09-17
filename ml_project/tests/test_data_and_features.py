"""
Unit tests for data loading and feature engineering modules.

This module contains unit tests for the data loading, preprocessing, and 
feature engineering functionality of the rockfall prediction pipeline.
"""

import os
import unittest
import tempfile
import pandas as pd
import numpy as np

# Add the project root to the Python path
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Import the modules to test
from rockfall_prediction.data.loader import load_csv_data, validate_data, clean_data
from rockfall_prediction.features.engineer import (
    create_interaction_terms, create_polynomial_features
)

class TestDataLoader(unittest.TestCase):
    """Test cases for data loader module."""
    
    def setUp(self):
        """Set up test environment."""
        # Create a temporary directory for test data
        self.test_dir = tempfile.mkdtemp()
        
        # Create sample data
        self.sample_data = pd.DataFrame({
            'slope_angle': [30, 45, 60, 75, np.nan],
            'rock_mass_rating': [50, 60, np.nan, 80, 70],
            'discontinuity_density': [2, 5, 8, np.nan, 4],
            'rainfall_mm': [50, 100, 150, 200, 75]
        })
        
        # Save sample data to a CSV file
        self.test_csv = os.path.join(self.test_dir, 'test_data.csv')
        self.sample_data.to_csv(self.test_csv, index=False)
    
    def tearDown(self):
        """Clean up test environment."""
        # Remove test directory
        import shutil
        shutil.rmtree(self.test_dir)
    
    def test_load_csv_data(self):
        """Test loading CSV data."""
        # Load the test data
        loaded_data = load_csv_data(self.test_csv)
        
        # Check if the data was loaded correctly
        self.assertEqual(loaded_data.shape, (5, 4))
        self.assertEqual(list(loaded_data.columns), 
                         ['slope_angle', 'rock_mass_rating', 'discontinuity_density', 'rainfall_mm'])
    
    def test_validate_data(self):
        """Test data validation."""
        # Test with valid data
        valid_columns = ['slope_angle', 'rock_mass_rating', 'discontinuity_density']
        validation_result = validate_data(self.sample_data, required_columns=valid_columns)
        self.assertTrue(validation_result)
        
        # Test with invalid columns
        invalid_columns = ['slope_angle', 'non_existent_column']
        with self.assertRaises(ValueError):
            validate_data(self.sample_data, required_columns=invalid_columns)
    
    def test_clean_data(self):
        """Test data cleaning."""
        # Test data cleaning with default parameters
        cleaned_data = clean_data(self.sample_data)
        
        # Check that NaN values are handled
        self.assertEqual(cleaned_data.isna().sum().sum(), 0)
        
        # Check that the shape is correct (no rows should be dropped by default)
        self.assertEqual(cleaned_data.shape[0], self.sample_data.shape[0])
        
        # Test with drop_na=True
        cleaned_data_drop = clean_data(self.sample_data, drop_na=True)
        self.assertTrue(cleaned_data_drop.shape[0] < self.sample_data.shape[0])
        self.assertEqual(cleaned_data_drop.isna().sum().sum(), 0)

class TestFeatureEngineering(unittest.TestCase):
    """Test cases for feature engineering module."""
    
    def setUp(self):
        """Set up test environment."""
        # Create sample data
        self.sample_data = pd.DataFrame({
            'slope_angle': [30, 45, 60, 75, 50],
            'rock_mass_rating': [50, 60, 70, 80, 75],
            'rainfall_mm': [50, 100, 150, 200, 75]
        })
    
    def test_create_interaction_terms(self):
        """Test creating interaction terms."""
        # Test with two features
        features = ['slope_angle', 'rainfall_mm']
        interaction_df = create_interaction_terms(self.sample_data, features)
        
        # Check if the interaction term was created
        expected_column = 'slope_angle_x_rainfall_mm'
        self.assertTrue(expected_column in interaction_df.columns)
        
        # Check if the values are correct
        expected_values = self.sample_data['slope_angle'] * self.sample_data['rainfall_mm']
        pd.testing.assert_series_equal(interaction_df[expected_column], expected_values)
    
    def test_create_polynomial_features(self):
        """Test creating polynomial features."""
        # Test with one feature and degree 2
        feature = 'slope_angle'
        poly_df = create_polynomial_features(self.sample_data, [feature], degree=2)
        
        # Check if the polynomial features were created
        expected_column = 'slope_angle_pow_2'
        self.assertTrue(expected_column in poly_df.columns)
        
        # Check if the values are correct
        expected_values = self.sample_data['slope_angle'] ** 2
        pd.testing.assert_series_equal(poly_df[expected_column], expected_values)

if __name__ == "__main__":
    unittest.main()