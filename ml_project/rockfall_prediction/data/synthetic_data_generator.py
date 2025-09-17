"""
Synthetic data generator for rockfall prediction model development.

This module creates realistic synthetic datasets that mimic geological,
environmental and sensor data for rockfall prediction. Useful for testing,
development, and demonstration when real data is not available.
"""

import os
import logging
from datetime import datetime, timedelta
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

def generate_location_ids(num_locations: int, prefix: str = "LOC") -> List[str]:
    """Generate unique location identifiers."""
    return [f"{prefix}{i:03d}" for i in range(1, num_locations + 1)]

def generate_geological_data(
    num_samples: int = 100,
    num_locations: int = 10,
    random_seed: Optional[int] = 42
) -> pd.DataFrame:
    """
    Generate synthetic geological survey data.
    
    Parameters
    ----------
    num_samples : int, optional
        Number of samples to generate, by default 100
    num_locations : int, optional
        Number of unique locations, by default 10
    random_seed : Optional[int], optional
        Random seed for reproducibility, by default 42
        
    Returns
    -------
    pd.DataFrame
        Dataframe containing synthetic geological data
    """
    if random_seed is not None:
        np.random.seed(random_seed)
    
    # Generate location IDs
    location_ids = generate_location_ids(num_locations)
    
    # Sample locations (with replacement to simulate multiple surveys at same location)
    locations = np.random.choice(location_ids, size=num_samples)
    
    # Generate survey dates spanning last 2 years
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=2*365)
    dates = [start_date + timedelta(days=int(x)) 
             for x in np.random.randint(0, (end_date - start_date).days, num_samples)]
    
    # Generate realistic geological parameters
    data = {
        "location_id": locations,
        "date": dates,
        "slope_angle": np.random.normal(65, 12, num_samples).clip(30, 90),
        "slope_height": np.random.normal(100, 30, num_samples).clip(10, 200),
        "rock_mass_rating": np.random.normal(60, 15, num_samples).clip(20, 95),
        "discontinuity_spacing": np.random.exponential(0.8, num_samples).clip(0.1, 5),
        "discontinuity_orientation": np.random.normal(45, 20, num_samples).clip(0, 90),
        "rock_density": np.random.normal(2650, 300, num_samples).clip(2000, 3500),
        "weathering_degree": np.random.normal(2.5, 1.2, num_samples).clip(0, 5)
    }
    
    df = pd.DataFrame(data)
    
    # Add some location-specific bias (some locations are inherently more risky)
    for i, loc in enumerate(location_ids):
        risk_bias = np.random.normal(0, 1)
        idx = df["location_id"] == loc
        
        # Apply location-specific bias
        df.loc[idx, "slope_angle"] += risk_bias * 5
        df.loc[idx, "rock_mass_rating"] -= risk_bias * 8
        df.loc[idx, "weathering_degree"] += risk_bias * 0.5
    
    # Round numerical values to appropriate precision
    df["slope_angle"] = np.round(df["slope_angle"], 1)
    df["slope_height"] = np.round(df["slope_height"], 1)
    df["rock_mass_rating"] = np.round(df["rock_mass_rating"], 0)
    df["discontinuity_spacing"] = np.round(df["discontinuity_spacing"], 2)
    df["discontinuity_orientation"] = np.round(df["discontinuity_orientation"], 1)
    df["rock_density"] = np.round(df["rock_density"], 0)
    df["weathering_degree"] = np.round(df["weathering_degree"], 1)
    
    logger.info(f"Generated synthetic geological data with {num_samples} samples")
    return df

def generate_weather_data(
    start_date: datetime,
    end_date: datetime,
    locations: List[str],
    random_seed: Optional[int] = 42
) -> pd.DataFrame:
    """
    Generate synthetic daily weather data for given locations and date range.
    
    Parameters
    ----------
    start_date : datetime
        Start date for weather data
    end_date : datetime
        End date for weather data (inclusive)
    locations : List[str]
        List of location IDs
    random_seed : Optional[int], optional
        Random seed for reproducibility, by default 42
        
    Returns
    -------
    pd.DataFrame
        Dataframe containing synthetic weather data
    """
    if random_seed is not None:
        np.random.seed(random_seed)
    
    # Calculate number of days in range
    num_days = (end_date - start_date).days + 1
    
    # Create date range
    date_range = [start_date + timedelta(days=i) for i in range(num_days)]
    
    # For each location, generate daily weather data
    weather_records = []
    for loc in locations:
        # Create location-specific weather patterns
        # Some locations have higher rainfall, temperature, etc.
        rainfall_base = np.random.uniform(30, 70)  # Base annual rainfall in mm
        temp_base = np.random.uniform(10, 25)      # Base annual temperature in Celsius
        
        # Seasonal weather patterns with some randomness
        for date in date_range:
            # Day of year from 0 to 1 (seasonal cycle)
            day_of_year = date.timetuple().tm_yday / 365.0
            
            # Seasonal temperature variation (sinusoidal pattern)
            season_factor = np.sin(2 * np.pi * day_of_year - np.pi/2)
            
            # Temperature follows seasonal pattern
            temp_mean = temp_base + 10 * season_factor
            temp_min = temp_mean - np.random.uniform(2, 8)
            temp_max = temp_mean + np.random.uniform(2, 8)
            
            # Rainfall is higher in certain seasons and has occasional heavy rain events
            rainfall_season = rainfall_base * (1 + 0.5 * season_factor)
            rainfall = max(0, np.random.exponential(rainfall_season/30))  # Daily rainfall
            
            # Random heavy rainfall events (about 5% of days)
            if np.random.random() < 0.05:
                rainfall += np.random.uniform(20, 100)
            
            # Create record
            weather_records.append({
                "location_id": loc,
                "timestamp": date,
                "rainfall_intensity": round(rainfall, 1),
                "temperature_min": round(temp_min, 1),
                "temperature_max": round(temp_max, 1),
                "temperature": round(temp_mean, 1),
                "humidity": round(np.random.normal(70, 15), 1),
            })
    
    df = pd.DataFrame(weather_records)
    
    logger.info(f"Generated synthetic weather data with {len(df)} records")
    return df

def generate_sensor_data(
    start_date: datetime,
    end_date: datetime,
    locations: List[str],
    reading_frequency: str = "1H",
    random_seed: Optional[int] = 42
) -> pd.DataFrame:
    """
    Generate synthetic sensor readings (e.g., seismic activity, ground movement).
    
    Parameters
    ----------
    start_date : datetime
        Start date for sensor data
    end_date : datetime
        End date for sensor data
    locations : List[str]
        List of location IDs
    reading_frequency : str, optional
        Pandas frequency string for sensor readings, by default "1H" (hourly)
    random_seed : Optional[int], optional
        Random seed for reproducibility, by default 42
        
    Returns
    -------
    pd.DataFrame
        Dataframe containing synthetic sensor readings
    """
    if random_seed is not None:
        np.random.seed(random_seed)
    
    # Create timestamp range with specified frequency
    timestamps = pd.date_range(start=start_date, end=end_date, freq=reading_frequency)
    
    # For each location, generate sensor readings
    sensor_records = []
    for loc in locations:
        # Define location-specific base values and patterns
        seismic_base = np.random.uniform(0.01, 0.1)  # Base seismic activity
        movement_base = np.random.uniform(0.1, 0.5)   # Base ground movement in mm
        
        # Each location has a random number of sensors (1-3)
        num_sensors = np.random.randint(1, 4)
        for sensor_id in range(1, num_sensors + 1):
            sensor_name = f"{loc}_S{sensor_id}"
            
            # Generate readings for this sensor
            for ts in timestamps:
                # Time of day effect (some patterns during day/night)
                hour_of_day = ts.hour
                time_factor = np.sin(hour_of_day * np.pi / 12)
                
                # Generate readings with some noise
                seismic = max(0, np.random.exponential(seismic_base) * (1 + 0.2 * time_factor))
                
                # Occasional seismic events (rare)
                if np.random.random() < 0.001:  # Very rare events
                    seismic += np.random.uniform(0.2, 1.0)
                
                # Ground movement correlates somewhat with seismic activity
                movement = max(0, np.random.normal(movement_base, 0.2) + seismic * 2)
                
                # Vibration readings
                vibration = max(0, np.random.gamma(2, seismic * 5))
                
                # Create record
                sensor_records.append({
                    "location_id": loc,
                    "sensor_id": sensor_name,
                    "timestamp": ts,
                    "seismic_activity": round(seismic, 3),
                    "ground_movement_mm": round(movement, 2),
                    "vibration": round(vibration, 2),
                })
    
    df = pd.DataFrame(sensor_records)
    
    logger.info(f"Generated synthetic sensor data with {len(df)} records")
    return df

def generate_historical_events(
    geological_df: pd.DataFrame,
    random_seed: Optional[int] = 42
) -> pd.DataFrame:
    """
    Generate synthetic historical rockfall events based on geological data.
    
    Parameters
    ----------
    geological_df : pd.DataFrame
        Dataframe containing geological survey data
    random_seed : Optional[int], optional
        Random seed for reproducibility, by default 42
        
    Returns
    -------
    pd.DataFrame
        Dataframe containing synthetic historical rockfall events
    """
    if random_seed is not None:
        np.random.seed(random_seed)
    
    # Get unique locations
    locations = geological_df["location_id"].unique()
    
    # Estimate risk factors from geological data
    location_risk = {}
    for loc in locations:
        loc_data = geological_df[geological_df["location_id"] == loc]
        
        # Calculate average risk factors
        avg_angle = loc_data["slope_angle"].mean() / 90  # Normalize to 0-1
        avg_rmr = 1 - (loc_data["rock_mass_rating"].mean() / 100)  # Invert so higher is riskier
        avg_spacing = 1 - min(1, loc_data["discontinuity_spacing"].mean() / 3)  # Invert, normalize
        
        # Combined risk (0-1 scale)
        risk = (0.4 * avg_angle + 0.4 * avg_rmr + 0.2 * avg_spacing)
        location_risk[loc] = risk
    
    # Generate events based on risk
    events = []
    for loc, risk in location_risk.items():
        # Number of events proportional to risk
        num_events = np.random.poisson(max(0.5, risk * 8))
        
        if num_events > 0:
            # Generate dates spanning last 5 years
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=5*365)
            
            # Generate random dates for events
            event_dates = sorted([
                start_date + timedelta(days=int(x)) 
                for x in np.random.randint(0, (end_date - start_date).days, num_events)
            ])
            
            # Generate event details
            for i, date in enumerate(event_dates):
                # Event volume based on risk and some randomness
                volume = np.random.exponential(risk * 50) + 5
                
                # Runout distance
                runout = np.random.normal(volume * 0.3, 5)
                
                # Add previous event details for the location
                previous_events = i
                days_since_last = (date - event_dates[i-1]).days if i > 0 else 365
                
                events.append({
                    "location_id": loc,
                    "date": date,
                    "event_volume_m3": round(volume, 1),
                    "runout_distance_m": round(max(1, runout), 1),
                    "previous_events": previous_events,
                    "days_since_last_event": days_since_last,
                    # Add outcome severity (categorical)
                    "severity_level": "very high" if volume > 100 else
                                     "high" if volume > 50 else
                                     "moderate" if volume > 20 else
                                     "low"
                })
    
    df = pd.DataFrame(events)
    
    logger.info(f"Generated {len(df)} synthetic historical rockfall events")
    return df

def generate_human_factors(
    locations: List[str],
    date_range: List[datetime],
    random_seed: Optional[int] = 42
) -> pd.DataFrame:
    """
    Generate synthetic human activity factors that might influence rockfalls.
    
    Parameters
    ----------
    locations : List[str]
        List of location IDs
    date_range : List[datetime]
        List of dates to generate data for
    random_seed : Optional[int], optional
        Random seed for reproducibility, by default 42
        
    Returns
    -------
    pd.DataFrame
        Dataframe containing synthetic human factors data
    """
    if random_seed is not None:
        np.random.seed(random_seed)
    
    records = []
    
    # For each location, determine typical human activity patterns
    for loc in locations:
        # Some locations have more human activity than others
        activity_level = np.random.uniform(0, 1)
        
        # Generate data for each date
        for date in date_range:
            # Weekday vs weekend effect
            is_weekday = date.weekday() < 5  # Monday-Friday
            
            # Blasting activity is more common on weekdays and at high activity locations
            blasting_prob = activity_level * 0.3 * (1.2 if is_weekday else 0.4)
            blasting = np.random.random() < blasting_prob
            
            # Excavation nearby is related to activity level
            excavation_prob = activity_level * 0.4
            excavation = np.random.random() < excavation_prob
            
            # Construction intensity (0-10 scale)
            construction_intensity = (
                np.random.gamma(2, 2) * activity_level if (blasting or excavation)
                else np.random.gamma(0.5, 1) * activity_level
            )
            
            # Traffic intensity (0-10 scale)
            traffic_intensity = np.random.normal(5, 2) * activity_level
            
            records.append({
                "location_id": loc,
                "date": date,
                "blasting_activity": blasting,
                "excavation_nearby": excavation,
                "construction_intensity": min(10, round(construction_intensity, 1)),
                "traffic_intensity": min(10, max(0, round(traffic_intensity, 1)))
            })
    
    df = pd.DataFrame(records)
    
    logger.info(f"Generated synthetic human factors data with {len(df)} records")
    return df

def create_synthetic_dataset(
    output_dir: str,
    num_locations: int = 20,
    days_of_data: int = 730,  # 2 years
    random_seed: int = 42
) -> None:
    """
    Create a complete synthetic dataset for rockfall prediction and save to CSV files.
    
    Parameters
    ----------
    output_dir : str
        Directory to save the generated CSV files
    num_locations : int, optional
        Number of unique locations, by default 20
    days_of_data : int, optional
        Number of days of data to generate, by default 730 (2 years)
    random_seed : int, optional
        Random seed for reproducibility, by default 42
    """
    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # Set consistent random seed
    np.random.seed(random_seed)
    
    # Define date range
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days_of_data)
    
    # Generate location IDs
    locations = generate_location_ids(num_locations)
    
    # 1. Generate geological survey data
    # Assume surveys are conducted periodically, not daily
    num_surveys = num_locations * 4  # Average 4 surveys per location over the period
    geological_df = generate_geological_data(num_surveys, num_locations, random_seed)
    geological_df.to_csv(os.path.join(output_dir, "geological_surveys.csv"), index=False)
    
    # 2. Generate weather data (daily)
    weather_df = generate_weather_data(start_date, end_date, locations, random_seed)
    weather_df.to_csv(os.path.join(output_dir, "weather_data.csv"), index=False)
    
    # 3. Generate sensor data (hourly)
    sensor_df = generate_sensor_data(start_date, end_date, locations, "1H", random_seed)
    sensor_df.to_csv(os.path.join(output_dir, "sensor_readings.csv"), index=False)
    
    # 4. Generate historical rockfall events
    events_df = generate_historical_events(geological_df, random_seed)
    events_df.to_csv(os.path.join(output_dir, "historical_events.csv"), index=False)
    
    # 5. Generate human factors data
    # Create a set of dates (weekly data points rather than daily)
    weekly_dates = [start_date + timedelta(days=i*7) for i in range(days_of_data // 7 + 1)]
    human_df = generate_human_factors(locations, weekly_dates, random_seed)
    human_df.to_csv(os.path.join(output_dir, "human_factors.csv"), index=False)
    
    logger.info(f"Successfully created synthetic dataset in {output_dir}")
    logger.info(f"  - {len(geological_df)} geological survey records")
    logger.info(f"  - {len(weather_df)} weather records")
    logger.info(f"  - {len(sensor_df)} sensor readings")
    logger.info(f"  - {len(events_df)} historical rockfall events")
    logger.info(f"  - {len(human_df)} human factors records")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, 
                      format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Example usage
    output_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "raw")
    create_synthetic_dataset(output_dir)