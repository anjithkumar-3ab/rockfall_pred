"""
Specialized loaders for geological, environmental, and sensor data.
"""

import logging
import os
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd

from rockfall_prediction.data.loader import clean_data, validate_data

logger = logging.getLogger(__name__)

def load_sensor_data(
    file_path: str,
    timestamp_col: str = "timestamp",
    sensor_id_col: Optional[str] = "sensor_id",
    resample_freq: Optional[str] = None
) -> pd.DataFrame:
    """
    Load time series sensor data with special handling for timestamps and multiple sensors.
    
    Parameters
    ----------
    file_path : str
        Path to the sensor data file (CSV).
    timestamp_col : str, optional
        Name of the timestamp column, by default "timestamp".
    sensor_id_col : Optional[str], optional
        Name of the sensor ID column, by default "sensor_id". Set to None if there's only one sensor.
    resample_freq : Optional[str], optional
        Pandas frequency string for resampling, by default None. Example: '1H' for hourly, '1D' for daily.
        
    Returns
    -------
    pd.DataFrame
        Dataframe containing cleaned and processed sensor data.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Sensor data file not found: {file_path}")
    
    try:
        # Load data
        df = pd.read_csv(file_path)
        
        # Validate required columns
        required_cols = [timestamp_col]
        if sensor_id_col is not None:
            required_cols.append(sensor_id_col)
            
        if not validate_data(df, required_cols):
            raise ValueError(f"Sensor data missing required columns: {required_cols}")
        
        # Convert timestamp column to datetime
        df[timestamp_col] = pd.to_datetime(df[timestamp_col])
        
        # Set timestamp as index
        df = df.set_index(timestamp_col)
        
        # Resample if needed
        if resample_freq:
            if sensor_id_col is not None:
                # Group by sensor ID, then resample each group
                sensor_dfs = []
                for sensor_id, group in df.groupby(sensor_id_col):
                    resampled = group.resample(resample_freq).mean()
                    resampled[sensor_id_col] = sensor_id  # Add back the sensor_id
                    sensor_dfs.append(resampled)
                df = pd.concat(sensor_dfs)
            else:
                # Resample without grouping
                df = df.resample(resample_freq).mean()
        
        return df
        
    except Exception as e:
        logger.error(f"Error loading sensor data: {e}")
        raise

def load_geological_survey(
    file_path: str,
    required_features: List[str] = None
) -> pd.DataFrame:
    """
    Load geological survey data with domain-specific validations.
    
    Parameters
    ----------
    file_path : str
        Path to the geological survey data file (CSV).
    required_features : List[str], optional
        List of required geological features, by default None.
        
    Returns
    -------
    pd.DataFrame
        Dataframe containing validated and cleaned geological survey data.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Geological survey file not found: {file_path}")
    
    # Set default required geological features if not provided
    if required_features is None:
        required_features = [
            "slope_angle", 
            "slope_height", 
            "rock_mass_rating", 
            "discontinuity_spacing"
        ]
    
    try:
        # Load data
        df = pd.read_csv(file_path)
        
        # Validate required columns
        if not validate_data(df, required_features):
            raise ValueError(f"Geological survey missing required features: {required_features}")
        
        # Domain-specific validations
        if "slope_angle" in df.columns:
            # Slope angles should be between 0 and 90 degrees
            invalid_angles = df[(df["slope_angle"] < 0) | (df["slope_angle"] > 90)].shape[0]
            if invalid_angles > 0:
                logger.warning(f"Found {invalid_angles} records with invalid slope angles")
                df = df[(df["slope_angle"] >= 0) & (df["slope_angle"] <= 90)]
        
        if "rock_mass_rating" in df.columns:
            # RMR typically ranges from 0 to 100
            invalid_rmr = df[(df["rock_mass_rating"] < 0) | (df["rock_mass_rating"] > 100)].shape[0]
            if invalid_rmr > 0:
                logger.warning(f"Found {invalid_rmr} records with invalid rock mass ratings")
                # Cap values instead of removing
                df.loc[df["rock_mass_rating"] < 0, "rock_mass_rating"] = 0
                df.loc[df["rock_mass_rating"] > 100, "rock_mass_rating"] = 100
        
        # Clean the data
        df = clean_data(df)
        
        return df
        
    except Exception as e:
        logger.error(f"Error loading geological survey data: {e}")
        raise

def load_weather_data(
    file_path: str,
    timestamp_col: str = "timestamp",
    location_col: Optional[str] = "location_id",
    required_variables: List[str] = None
) -> pd.DataFrame:
    """
    Load meteorological data with special handling for time series weather variables.
    
    Parameters
    ----------
    file_path : str
        Path to the weather data file (CSV).
    timestamp_col : str, optional
        Name of the timestamp column, by default "timestamp".
    location_col : Optional[str], optional
        Name of the location identifier column, by default "location_id".
    required_variables : List[str], optional
        List of required weather variables, by default None.
        
    Returns
    -------
    pd.DataFrame
        Dataframe containing processed weather data.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Weather data file not found: {file_path}")
    
    # Set default required weather variables if not provided
    if required_variables is None:
        required_variables = [
            "rainfall_intensity", 
            "temperature"
        ]
    
    try:
        # Load data
        df = pd.read_csv(file_path)
        
        # Convert timestamp column to datetime
        df[timestamp_col] = pd.to_datetime(df[timestamp_col])
        
        # Validate required columns
        required_cols = [timestamp_col] + required_variables
        if location_col is not None:
            required_cols.append(location_col)
            
        if not validate_data(df, required_cols):
            missing = [col for col in required_cols if col not in df.columns]
            logger.warning(f"Weather data missing some required variables: {missing}")
        
        # Calculate derived weather features
        if "temperature_min" in df.columns and "temperature_max" in df.columns:
            df["temperature_variation"] = df["temperature_max"] - df["temperature_min"]
            logger.info("Added temperature_variation as derived feature")
        
        # Calculate moving averages for relevant columns
        if "rainfall_intensity" in df.columns:
            # Set timestamp as index for time-based operations
            df = df.set_index(timestamp_col)
            
            if location_col is not None:
                # Group by location for rolling calculations
                for location, group in df.groupby(location_col):
                    # 7-day rolling average rainfall
                    group_df = df.loc[df[location_col] == location]
                    df.loc[df[location_col] == location, "rainfall_7day_avg"] = (
                        group_df["rainfall_intensity"].rolling(window=7, min_periods=1).mean()
                    )
            else:
                # Calculate rolling average without grouping
                df["rainfall_7day_avg"] = df["rainfall_intensity"].rolling(window=7, min_periods=1).mean()
            
            # Reset index to get timestamp back as column
            df = df.reset_index()
        
        # Clean the data
        df = clean_data(df)
        
        return df
        
    except Exception as e:
        logger.error(f"Error loading weather data: {e}")
        raise

def merge_datasets(
    geological_df: pd.DataFrame,
    weather_df: pd.DataFrame,
    sensor_df: Optional[pd.DataFrame] = None,
    location_join_col: str = "location_id",
    date_join_col: str = "date",
    sensor_agg_dict: Optional[Dict[str, str]] = None
) -> pd.DataFrame:
    """
    Merge geological, weather, and sensor datasets into a single dataframe.
    
    Parameters
    ----------
    geological_df : pd.DataFrame
        Dataframe containing geological survey data.
    weather_df : pd.DataFrame
        Dataframe containing weather data.
    sensor_df : Optional[pd.DataFrame], optional
        Dataframe containing sensor data, by default None.
    location_join_col : str, optional
        Column used to join datasets by location, by default "location_id".
    date_join_col : str, optional
        Column used to join datasets by date, by default "date".
    sensor_agg_dict : Optional[Dict[str, str]], optional
        Dictionary mapping sensor columns to aggregation functions, by default None.
        Example: {'vibration': 'max', 'temperature': 'mean'}
        
    Returns
    -------
    pd.DataFrame
        Combined dataframe with features from all datasets.
    """
    # Ensure join columns exist
    for df_name, df in [("geological", geological_df), ("weather", weather_df)]:
        if location_join_col not in df.columns:
            raise ValueError(f"{df_name} dataset missing location join column: {location_join_col}")
    
    # If timestamp is in datetime format, extract date for joining
    if "timestamp" in weather_df.columns and pd.api.types.is_datetime64_any_dtype(weather_df["timestamp"]):
        weather_df[date_join_col] = weather_df["timestamp"].dt.date
    
    # Aggregate weather data by date and location
    weather_agg = weather_df.groupby([location_join_col, date_join_col]).agg({
        'rainfall_intensity': 'sum',
        'temperature': 'mean' if 'temperature' in weather_df.columns else None,
        'temperature_variation': 'max' if 'temperature_variation' in weather_df.columns else None
    }).reset_index().dropna(axis=1)
    
    # Merge geological and weather data
    merged_df = pd.merge(
        geological_df,
        weather_agg,
        on=location_join_col,
        how='left'
    )
    
    # Add sensor data if available
    if sensor_df is not None:
        if sensor_agg_dict is None:
            # Default aggregations
            sensor_agg_dict = {col: 'mean' for col in sensor_df.columns 
                              if col not in [location_join_col, 'timestamp', 'sensor_id']}
        
        # Extract date from timestamp if needed
        if "timestamp" in sensor_df.columns and pd.api.types.is_datetime64_any_dtype(sensor_df["timestamp"]):
            sensor_df[date_join_col] = sensor_df["timestamp"].dt.date
        
        # Aggregate sensor data
        sensor_agg = sensor_df.groupby([location_join_col, date_join_col]).agg(sensor_agg_dict).reset_index()
        
        # Merge with combined data
        merged_df = pd.merge(
            merged_df,
            sensor_agg,
            on=[location_join_col, date_join_col],
            how='left'
        )
    
    # Handle any missing values from the join
    merged_df = clean_data(merged_df)
    
    return merged_df