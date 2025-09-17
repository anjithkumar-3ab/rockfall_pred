"""
Data loader module for rockfall prediction.
This module provides functions for loading and preprocessing data from various sources.
"""

import os
import logging
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import MinMaxScaler, StandardScaler

logger = logging.getLogger(__name__)

# Constants for column types based on frontend data model
GEOLOGICAL_FEATURES = [
    "slope_angle", 
    "slope_height", 
    "rock_mass_rating", 
    "discontinuity_spacing", 
    "discontinuity_orientation", 
    "rock_density"
]

ENVIRONMENTAL_FEATURES = [
    "rainfall_intensity", 
    "seismic_activity", 
    "temperature_variation", 
    "weathering_degree"
]

HISTORICAL_FEATURES = [
    "previous_rockfalls", 
    "time_since_last_event"
]

HUMAN_FACTORS = [
    "blasting_activity", 
    "excavation_nearby"
]

# All features combined
ALL_FEATURES = GEOLOGICAL_FEATURES + ENVIRONMENTAL_FEATURES + HISTORICAL_FEATURES + HUMAN_FACTORS

# Target variables
TARGET_VARIABLES = [
    "probability_of_failure",
    "severity_level",
    "potential_volume",
    "runout_distance"
]

def load_csv_data(file_path: str, **kwargs) -> pd.DataFrame:
    """
    Load data from a CSV file.
    
    Parameters
    ----------
    file_path : str
        Path to the CSV file.
    **kwargs : dict
        Additional arguments to pass to pandas.read_csv().
        
    Returns
    -------
    pd.DataFrame
        Dataframe containing the loaded data.
        
    Raises
    ------
    FileNotFoundError
        If the file does not exist.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")
    
    logger.info(f"Loading data from {file_path}")
    try:
        df = pd.read_csv(file_path, **kwargs)
        logger.info(f"Successfully loaded data with {df.shape[0]} rows and {df.shape[1]} columns")
        return df
    except Exception as e:
        logger.error(f"Error loading data from {file_path}: {e}")
        raise

def validate_data(df: pd.DataFrame, required_columns: List[str] = None) -> bool:
    """
    Validate that the dataframe contains all required columns and data types.
    
    Parameters
    ----------
    df : pd.DataFrame
        The dataframe to validate.
    required_columns : List[str], optional
        List of column names that must be present, by default None.
        
    Returns
    -------
    bool
        True if the dataframe is valid, False otherwise.
        
    Notes
    -----
    Logs details about missing columns or other validation issues.
    """
    if required_columns is None:
        required_columns = []
    
    # Check for required columns
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        logger.warning(f"Missing required columns: {missing_columns}")
        return False
    
    # Check for empty dataframe
    if df.empty:
        logger.warning("Dataframe is empty")
        return False
    
    # Basic checks passed
    return True

def clean_data(df: pd.DataFrame, 
               handle_missing: str = "impute", 
               handle_outliers: bool = True,
               columns_to_clean: List[str] = None) -> pd.DataFrame:
    """
    Clean the dataframe by handling missing values and outliers.
    
    Parameters
    ----------
    df : pd.DataFrame
        The dataframe to clean.
    handle_missing : str, optional
        Strategy for handling missing values: 'impute', 'drop', or 'none', by default "impute".
    handle_outliers : bool, optional
        Whether to detect and handle outliers, by default True.
    columns_to_clean : List[str], optional
        Specific columns to clean, by default None (all columns).
        
    Returns
    -------
    pd.DataFrame
        Cleaned dataframe.
    """
    df_cleaned = df.copy()
    
    if columns_to_clean is None:
        # Default to numeric columns if not specified
        columns_to_clean = df.select_dtypes(include=np.number).columns.tolist()
    
    # Handle missing values
    if handle_missing == "drop":
        before_count = df_cleaned.shape[0]
        df_cleaned = df_cleaned.dropna(subset=columns_to_clean)
        after_count = df_cleaned.shape[0]
        logger.info(f"Dropped {before_count - after_count} rows with missing values")
    
    elif handle_missing == "impute":
        for col in columns_to_clean:
            if col in df_cleaned.columns and df_cleaned[col].isna().any():
                if df_cleaned[col].dtype in [np.int64, np.float64]:
                    imputer = SimpleImputer(strategy="median")
                    df_cleaned[col] = imputer.fit_transform(df_cleaned[[col]])
                    logger.info(f"Imputed missing values in column {col} with median")
                elif df_cleaned[col].dtype == bool:
                    # For boolean columns, impute with most frequent value
                    df_cleaned[col] = df_cleaned[col].fillna(df_cleaned[col].mode()[0])
                    logger.info(f"Imputed missing values in column {col} with mode")
    
    # Handle outliers using IQR method
    if handle_outliers:
        for col in columns_to_clean:
            if col in df_cleaned.columns and df_cleaned[col].dtype in [np.int64, np.float64]:
                Q1 = df_cleaned[col].quantile(0.25)
                Q3 = df_cleaned[col].quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                # Count outliers
                outliers = df_cleaned[(df_cleaned[col] < lower_bound) | (df_cleaned[col] > upper_bound)]
                outlier_count = len(outliers)
                
                if outlier_count > 0:
                    logger.info(f"Found {outlier_count} outliers in column {col}")
                    
                    # Cap outliers instead of removing them
                    df_cleaned.loc[df_cleaned[col] < lower_bound, col] = lower_bound
                    df_cleaned.loc[df_cleaned[col] > upper_bound, col] = upper_bound
                    logger.info(f"Capped outliers in column {col}")
    
    return df_cleaned

def scale_features(df: pd.DataFrame, 
                   method: str = "standard", 
                   columns_to_scale: List[str] = None) -> Tuple[pd.DataFrame, Union[StandardScaler, MinMaxScaler]]:
    """
    Scale numerical features using StandardScaler or MinMaxScaler.
    
    Parameters
    ----------
    df : pd.DataFrame
        The dataframe containing features to scale.
    method : str, optional
        Scaling method: 'standard' or 'minmax', by default "standard".
    columns_to_scale : List[str], optional
        Columns to scale, by default None (all numerical columns).
        
    Returns
    -------
    Tuple[pd.DataFrame, Union[StandardScaler, MinMaxScaler]]
        Tuple of (dataframe with scaled features, fitted scaler object)
    """
    df_scaled = df.copy()
    
    if columns_to_scale is None:
        # Default to numeric columns
        columns_to_scale = df.select_dtypes(include=np.number).columns.tolist()
    
    if method == "standard":
        scaler = StandardScaler()
    elif method == "minmax":
        scaler = MinMaxScaler()
    else:
        raise ValueError(f"Unknown scaling method: {method}. Use 'standard' or 'minmax'.")
    
    # Apply scaling only to specified columns
    if columns_to_scale:
        df_scaled[columns_to_scale] = scaler.fit_transform(df[columns_to_scale])
        logger.info(f"Scaled {len(columns_to_scale)} columns using {method} scaling")
    
    return df_scaled, scaler

def load_and_preprocess_data(
    file_path: str,
    handle_missing: str = "impute",
    handle_outliers: bool = True,
    scaling_method: Optional[str] = "standard",
    test_size: float = 0.2,
    random_state: int = 42
) -> Dict:
    """
    Load and preprocess data in a single function.
    
    Parameters
    ----------
    file_path : str
        Path to the data file.
    handle_missing : str, optional
        Strategy for handling missing values, by default "impute".
    handle_outliers : bool, optional
        Whether to handle outliers, by default True.
    scaling_method : Optional[str], optional
        Scaling method (None for no scaling), by default "standard".
    test_size : float, optional
        Proportion of data to use for testing, by default 0.2.
    random_state : int, optional
        Random state for reproducibility, by default 42.
        
    Returns
    -------
    Dict
        Dictionary containing:
        - 'X_train': Training features
        - 'X_test': Testing features
        - 'y_train': Training targets
        - 'y_test': Testing targets
        - 'scaler': Fitted scaler object (if scaling was applied)
        - 'feature_names': List of feature names
        - 'target_names': List of target names
    """
    from sklearn.model_selection import train_test_split
    
    # Load the data
    df = load_csv_data(file_path)
    
    # Validate data
    if not validate_data(df):
        logger.warning("Data validation failed, continuing with available columns")
    
    # Identify feature and target columns based on data
    features = [col for col in df.columns if col.lower() in [f.lower() for f in ALL_FEATURES]]
    targets = [col for col in df.columns if col.lower() in [t.lower() for t in TARGET_VARIABLES]]
    
    if not features:
        raise ValueError("No valid feature columns found in data")
    
    if not targets:
        logger.warning("No target columns identified. Proceeding with feature preprocessing only.")
    
    # Clean the data
    df = clean_data(df, handle_missing=handle_missing, handle_outliers=handle_outliers)
    
    # Split into features and targets
    X = df[features] if features else df
    y = df[targets] if targets else None
    
    # Train-test split
    if y is not None:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state
        )
    else:
        X_train, X_test = train_test_split(X, test_size=test_size, random_state=random_state)
        y_train, y_test = None, None
    
    # Scale features
    scaler = None
    if scaling_method is not None and scaling_method in ["standard", "minmax"]:
        X_train, scaler = scale_features(X_train, method=scaling_method)
        # Use the same scaler for test data
        if scaler is not None:
            X_test[X_train.columns] = scaler.transform(X_test[X_train.columns])
    
    result = {
        'X_train': X_train,
        'X_test': X_test,
        'y_train': y_train,
        'y_test': y_test,
        'scaler': scaler,
        'feature_names': features,
        'target_names': targets
    }
    
    return result