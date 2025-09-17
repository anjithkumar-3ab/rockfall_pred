"""
Feature engineering module for rockfall prediction.

This module provides functions for transforming raw data into
features suitable for machine learning models, including feature
selection, transformation, encoding and creation of interaction terms.
"""

import logging
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import (
    OneHotEncoder, 
    StandardScaler, 
    RobustScaler, 
    PowerTransformer,
    QuantileTransformer
)

logger = logging.getLogger(__name__)

def create_interaction_terms(
    df: pd.DataFrame,
    feature_pairs: List[Tuple[str, str]],
    method: str = "multiply"
) -> pd.DataFrame:
    """
    Create interaction terms between specified feature pairs.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe with features
    feature_pairs : List[Tuple[str, str]]
        List of feature pairs to create interactions for
    method : str, optional
        Method to use for interaction ('multiply', 'divide', 'add', 'subtract'), by default "multiply"
        
    Returns
    -------
    pd.DataFrame
        Dataframe with added interaction terms
    """
    df_result = df.copy()
    
    for col1, col2 in feature_pairs:
        if col1 not in df.columns or col2 not in df.columns:
            logger.warning(f"Columns {col1} or {col2} not in dataframe, skipping interaction")
            continue
        
        # Skip if either column has non-numeric data
        if not (np.issubdtype(df[col1].dtype, np.number) and 
                np.issubdtype(df[col2].dtype, np.number)):
            logger.warning(f"Columns {col1} or {col2} are not numeric, skipping interaction")
            continue
            
        interaction_name = f"{col1}_{method}_{col2}"
        
        # Create the interaction term
        if method == "multiply":
            df_result[interaction_name] = df[col1] * df[col2]
        elif method == "divide":
            # Avoid division by zero
            divisor = df[col2].copy()
            divisor = divisor.replace(0, np.nan)
            df_result[interaction_name] = df[col1] / divisor
            df_result[interaction_name] = df_result[interaction_name].fillna(0)
        elif method == "add":
            df_result[interaction_name] = df[col1] + df[col2]
        elif method == "subtract":
            df_result[interaction_name] = df[col1] - df[col2]
        else:
            logger.warning(f"Unknown interaction method: {method}")
            continue
            
        logger.info(f"Created interaction term: {interaction_name}")
    
    return df_result

def create_polynomial_features(
    df: pd.DataFrame,
    columns: List[str],
    degree: int = 2
) -> pd.DataFrame:
    """
    Create polynomial features for specified columns.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe
    columns : List[str]
        List of columns to create polynomial features for
    degree : int, optional
        Degree of the polynomial features, by default 2
        
    Returns
    -------
    pd.DataFrame
        Dataframe with added polynomial features
    """
    df_result = df.copy()
    
    for col in columns:
        if col not in df.columns:
            logger.warning(f"Column {col} not in dataframe, skipping polynomial features")
            continue
            
        # Skip if column has non-numeric data
        if not np.issubdtype(df[col].dtype, np.number):
            logger.warning(f"Column {col} is not numeric, skipping polynomial features")
            continue
            
        # Create polynomial features
        for d in range(2, degree + 1):
            poly_name = f"{col}_pow{d}"
            df_result[poly_name] = df[col] ** d
            logger.info(f"Created polynomial feature: {poly_name}")
    
    return df_result

def bin_numeric_feature(
    df: pd.DataFrame,
    column: str,
    num_bins: int = 5,
    strategy: str = "quantile",
    labels: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Bin a numeric feature into categories.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe
    column : str
        Column to bin
    num_bins : int, optional
        Number of bins to create, by default 5
    strategy : str, optional
        Strategy for binning ('quantile', 'uniform', or 'kmeans'), by default "quantile"
    labels : Optional[List[str]], optional
        Labels for the bins, by default None (uses bin edges as labels)
        
    Returns
    -------
    pd.DataFrame
        Dataframe with binned feature added
    """
    df_result = df.copy()
    
    if column not in df.columns:
        logger.warning(f"Column {column} not in dataframe, skipping binning")
        return df_result
        
    # Skip if column has non-numeric data
    if not np.issubdtype(df[column].dtype, np.number):
        logger.warning(f"Column {column} is not numeric, skipping binning")
        return df_result
        
    binned_name = f"{column}_binned"
    
    # Create bins
    if strategy == "quantile":
        bins = pd.qcut(df[column], q=num_bins, duplicates='drop', labels=labels)
    elif strategy == "uniform":
        bins = pd.cut(df[column], bins=num_bins, labels=labels)
    elif strategy == "kmeans":
        from sklearn.cluster import KMeans
        
        # Reshape data for KMeans
        data = df[column].values.reshape(-1, 1)
        kmeans = KMeans(n_clusters=num_bins, random_state=42)
        cluster_labels = kmeans.fit_predict(data)
        
        # Create bin labels
        centers = kmeans.cluster_centers_.flatten()
        center_order = np.argsort(centers)
        
        # Reorder cluster labels by center values
        mapping = {old_label: new_label for new_label, old_label in enumerate(center_order)}
        bins = pd.Series([mapping[label] for label in cluster_labels])
        
        # If custom labels provided, map them
        if labels is not None and len(labels) == num_bins:
            bins = bins.map(dict(enumerate(labels)))
    else:
        logger.warning(f"Unknown binning strategy: {strategy}")
        return df_result
        
    df_result[binned_name] = bins
    logger.info(f"Created binned feature: {binned_name}")
    
    return df_result

def create_rolling_features(
    df: pd.DataFrame,
    time_column: str,
    value_columns: List[str],
    windows: List[int],
    group_column: Optional[str] = None,
    agg_functions: List[str] = ["mean", "std", "min", "max"]
) -> pd.DataFrame:
    """
    Create rolling window features for time series data.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe
    time_column : str
        Column containing timestamps
    value_columns : List[str]
        Columns to create rolling features for
    windows : List[int]
        Window sizes (number of periods)
    group_column : Optional[str], optional
        Column to group by (e.g., location ID), by default None
    agg_functions : List[str], optional
        Aggregation functions to apply, by default ["mean", "std", "min", "max"]
        
    Returns
    -------
    pd.DataFrame
        Dataframe with added rolling features
    """
    df_result = df.copy()
    
    # Ensure time column is datetime
    if time_column not in df.columns:
        logger.warning(f"Time column {time_column} not in dataframe, skipping rolling features")
        return df_result
        
    # Convert to datetime if it's not already
    if not pd.api.types.is_datetime64_any_dtype(df[time_column]):
        try:
            df_result[time_column] = pd.to_datetime(df[time_column])
        except:
            logger.warning(f"Could not convert {time_column} to datetime, skipping rolling features")
            return df_result
    
    # Sort by time
    df_result = df_result.sort_values(by=time_column)
    
    # Set time as index for rolling operations
    df_result = df_result.set_index(time_column)
    
    for column in value_columns:
        if column not in df.columns:
            logger.warning(f"Column {column} not in dataframe, skipping")
            continue
            
        # Skip if column has non-numeric data
        if not np.issubdtype(df[column].dtype, np.number):
            logger.warning(f"Column {column} is not numeric, skipping rolling features")
            continue
            
        # Create rolling features
        for window in windows:
            for agg_func in agg_functions:
                # If grouping, apply rolling window by group
                if group_column and group_column in df.columns:
                    feature_name = f"{column}_roll{window}_{agg_func}"
                    groups = df_result.groupby(group_column)
                    
                    # Apply rolling window to each group
                    rolled = groups[column].rolling(window=window, min_periods=1).agg(agg_func)
                    df_result[feature_name] = rolled
                else:
                    feature_name = f"{column}_roll{window}_{agg_func}"
                    df_result[feature_name] = df_result[column].rolling(window=window, min_periods=1).agg(agg_func)
                    
                logger.info(f"Created rolling feature: {feature_name}")
    
    # Reset index to get time column back
    df_result = df_result.reset_index()
    
    return df_result

class DomainSpecificTransformer(BaseEstimator, TransformerMixin):
    """
    Custom transformer for domain-specific feature engineering for rockfall prediction.
    
    This transformer applies domain knowledge to create meaningful features
    from raw geological, environmental, and historical data.
    """
    
    def __init__(self, 
                create_risk_scores: bool = True, 
                create_combined_features: bool = True,
                create_domain_ratios: bool = True):
        """
        Initialize the transformer.
        
        Parameters
        ----------
        create_risk_scores : bool, optional
            Whether to create domain-specific risk scores, by default True
        create_combined_features : bool, optional
            Whether to create combined features, by default True
        create_domain_ratios : bool, optional
            Whether to create geologically meaningful ratios, by default True
        """
        self.create_risk_scores = create_risk_scores
        self.create_combined_features = create_combined_features
        self.create_domain_ratios = create_domain_ratios
        
    def fit(self, X, y=None):
        # No fitting needed, just return self
        return self
        
    def transform(self, X):
        """
        Transform the data by creating domain-specific features.
        
        Parameters
        ----------
        X : pd.DataFrame
            Input dataframe
            
        Returns
        -------
        pd.DataFrame
            Transformed dataframe with additional features
        """
        X_transformed = X.copy()
        
        # Create risk scores based on domain knowledge
        if self.create_risk_scores:
            # Geological risk score
            geological_cols = ['slope_angle', 'rock_mass_rating', 'discontinuity_spacing']
            if all(col in X.columns for col in geological_cols):
                # Higher slope angle, lower RMR, and lower spacing increases risk
                X_transformed['geological_risk_score'] = (
                    X['slope_angle'] / 90 +  # Normalized to 0-1
                    (100 - X['rock_mass_rating']) / 100 +  # Invert so higher is riskier
                    (1 / (X['discontinuity_spacing'] + 0.1))  # Add small constant to avoid division by zero
                ) / 3  # Average the factors
                
            # Environmental risk score
            env_cols = ['rainfall_intensity', 'weathering_degree', 'temperature_variation']
            if all(col in X.columns for col in env_cols):
                # Higher rainfall, weathering, and temperature variation increases risk
                X_transformed['environmental_risk_score'] = (
                    np.clip(X['rainfall_intensity'] / 100, 0, 1) +  # Normalize and clip
                    X['weathering_degree'] / 5 +  # Assuming scale 0-5
                    np.clip(X['temperature_variation'] / 30, 0, 1)  # Normalize and clip
                ) / 3  # Average the factors
                
            # Historical risk score
            hist_cols = ['previous_rockfalls', 'time_since_last_event']
            if all(col in X.columns for col in hist_cols):
                # More previous events and shorter time since last event increases risk
                X_transformed['historical_risk_score'] = (
                    np.clip(X['previous_rockfalls'] / 10, 0, 1) +  # Normalize and clip
                    np.clip(1 - (X['time_since_last_event'] / 365), 0, 1)  # Invert, normalize and clip
                ) / 2  # Average the factors
                
        # Create combined features
        if self.create_combined_features:
            # Slope instability index (combines slope angle and height)
            if 'slope_angle' in X.columns and 'slope_height' in X.columns:
                X_transformed['slope_instability_index'] = (
                    X['slope_angle'] * np.log1p(X['slope_height']) / 100
                )
                
            # Discontinuity hazard (combines orientation and spacing)
            disc_cols = ['discontinuity_orientation', 'discontinuity_spacing']
            if all(col in X.columns for col in disc_cols):
                # Unfavorable orientation (close to slope angle) and tight spacing increases risk
                X_transformed['discontinuity_hazard'] = (
                    (90 - X['discontinuity_orientation']) / 90 *  # Normalized orientation factor
                    (1 / (X['discontinuity_spacing'] + 0.1))  # Spacing factor (inverse)
                )
                
            # Weather impact score (rainfall * weathering)
            if 'rainfall_intensity' in X.columns and 'weathering_degree' in X.columns:
                X_transformed['weather_impact_score'] = (
                    X['rainfall_intensity'] * (X['weathering_degree'] + 1) / 100
                )
                
        # Create geologically meaningful ratios
        if self.create_domain_ratios:
            # Height to angle ratio - relevant for stability
            if 'slope_height' in X.columns and 'slope_angle' in X.columns:
                X_transformed['height_to_angle_ratio'] = X['slope_height'] / (X['slope_angle'] + 1)
                
            # Density to RMR ratio
            if 'rock_density' in X.columns and 'rock_mass_rating' in X.columns:
                X_transformed['density_to_rmr_ratio'] = X['rock_density'] / (X['rock_mass_rating'] + 1)
                
        return X_transformed

def select_features_by_importance(
    X: pd.DataFrame,
    y: np.ndarray,
    n_features: int = 10,
    method: str = "mutual_info"
) -> List[str]:
    """
    Select most important features based on statistical tests.
    
    Parameters
    ----------
    X : pd.DataFrame
        Feature dataframe
    y : np.ndarray
        Target values
    n_features : int, optional
        Number of features to select, by default 10
    method : str, optional
        Method to use ('mutual_info', 'f_test', or 'chi2'), by default "mutual_info"
        
    Returns
    -------
    List[str]
        List of selected feature names
    """
    from sklearn.feature_selection import (
        SelectKBest, 
        mutual_info_regression, 
        mutual_info_classif,
        f_regression,
        f_classif,
        chi2
    )
    
    # Determine if regression or classification task
    is_regression = np.issubdtype(y.dtype, np.number)
    
    # Select features based on the method
    if method == "mutual_info":
        if is_regression:
            selector = SelectKBest(mutual_info_regression, k=n_features)
        else:
            selector = SelectKBest(mutual_info_classif, k=n_features)
    elif method == "f_test":
        if is_regression:
            selector = SelectKBest(f_regression, k=n_features)
        else:
            selector = SelectKBest(f_classif, k=n_features)
    elif method == "chi2":
        # Chi2 requires non-negative features
        if is_regression:
            logger.warning("Chi2 not suitable for regression, using mutual information instead")
            selector = SelectKBest(mutual_info_regression, k=n_features)
        else:
            # Ensure all values are non-negative
            X_non_neg = X.copy()
            for col in X_non_neg.columns:
                if X_non_neg[col].min() < 0:
                    X_non_neg[col] = X_non_neg[col] - X_non_neg[col].min()
            selector = SelectKBest(chi2, k=n_features)
            X = X_non_neg
    else:
        logger.warning(f"Unknown feature selection method: {method}, using mutual information")
        if is_regression:
            selector = SelectKBest(mutual_info_regression, k=n_features)
        else:
            selector = SelectKBest(mutual_info_classif, k=n_features)
    
    # Fit the selector
    selector.fit(X, y)
    
    # Get the selected feature names
    mask = selector.get_support()
    selected_features = X.columns[mask].tolist()
    
    logger.info(f"Selected {len(selected_features)} features using {method} method")
    return selected_features

def engineer_features(
    df: pd.DataFrame,
    categorical_features: List[str] = None,
    numerical_features: List[str] = None,
    create_interactions: bool = True,
    create_polynomials: bool = True,
    apply_domain_transforms: bool = True,
    scaling_method: str = "robust"
) -> Tuple[pd.DataFrame, ColumnTransformer]:
    """
    Apply a complete feature engineering pipeline to the dataframe.
    
    Parameters
    ----------
    df : pd.DataFrame
        Input dataframe
    categorical_features : List[str], optional
        List of categorical features, by default None (auto-detected)
    numerical_features : List[str], optional
        List of numerical features, by default None (auto-detected)
    create_interactions : bool, optional
        Whether to create interaction terms, by default True
    create_polynomials : bool, optional
        Whether to create polynomial features, by default True
    apply_domain_transforms : bool, optional
        Whether to apply domain-specific transformations, by default True
    scaling_method : str, optional
        Method for scaling numerical features ('standard', 'robust', 'power', 'quantile'),
        by default "robust"
        
    Returns
    -------
    Tuple[pd.DataFrame, ColumnTransformer]
        Tuple of (transformed dataframe, fitted column transformer)
    """
    # Make a copy to avoid modifying the original
    df_result = df.copy()
    
    # Auto-detect feature types if not provided
    if categorical_features is None:
        categorical_features = df.select_dtypes(include=['object', 'category', 'bool']).columns.tolist()
        
    if numerical_features is None:
        numerical_features = df.select_dtypes(include=['int64', 'float64']).columns.tolist()
    
    # Apply domain-specific transformations first
    if apply_domain_transforms:
        domain_transformer = DomainSpecificTransformer()
        df_result = domain_transformer.transform(df_result)
        
        # Update numerical features list with newly created features
        new_features = [col for col in df_result.columns if col not in df.columns]
        numerical_features.extend(new_features)
    
    # Create interaction terms between numerical features
    if create_interactions and len(numerical_features) > 1:
        # Generate some potentially useful pairs
        # This is a simplified approach - in practice, you'd use domain knowledge
        # to determine which interactions make sense
        important_geo_features = [col for col in numerical_features 
                               if any(term in col.lower() for term in 
                                    ['slope', 'rock', 'discontinuity'])]
        
        important_env_features = [col for col in numerical_features 
                                if any(term in col.lower() for term in 
                                     ['rainfall', 'seismic', 'temperature'])]
        
        # Create interactions between geological and environmental features
        feature_pairs = []
        for geo_feature in important_geo_features[:3]:  # Limit to avoid explosion
            for env_feature in important_env_features[:3]:
                feature_pairs.append((geo_feature, env_feature))
                
        # Create the interactions
        if feature_pairs:
            df_result = create_interaction_terms(df_result, feature_pairs)
            
            # Update numerical features list
            new_features = [col for col in df_result.columns if col not in df.columns]
            numerical_features.extend(new_features)
    
    # Create polynomial features for important numerical features
    if create_polynomials:
        # Select a subset of numerical features to avoid feature explosion
        polynomial_candidates = [col for col in numerical_features 
                              if any(term in col.lower() for term in 
                                   ['angle', 'height', 'rating', 'risk'])]
        
        if polynomial_candidates:
            df_result = create_polynomial_features(df_result, polynomial_candidates[:5], degree=2)
            
            # Update numerical features list
            new_features = [col for col in df_result.columns if col not in df.columns]
            numerical_features.extend(new_features)
    
    # Build the column transformer for preprocessing
    transformers = []
    
    # Add categorical feature preprocessing
    if categorical_features:
        transformers.append(
            ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features)
        )
    
    # Add numerical feature preprocessing
    if numerical_features:
        if scaling_method == "standard":
            num_transformer = StandardScaler()
        elif scaling_method == "robust":
            num_transformer = RobustScaler()
        elif scaling_method == "power":
            num_transformer = PowerTransformer()
        elif scaling_method == "quantile":
            num_transformer = QuantileTransformer(output_distribution='normal')
        else:
            logger.warning(f"Unknown scaling method: {scaling_method}, using RobustScaler")
            num_transformer = RobustScaler()
            
        transformers.append(
            ('num', num_transformer, numerical_features)
        )
    
    # Create and fit the column transformer
    preprocessor = ColumnTransformer(
        transformers=transformers,
        remainder='drop'
    )
    
    # Fit and transform the data
    transformed_data = preprocessor.fit_transform(df_result)
    
    # Create a dataframe from the transformed data
    # Get the feature names from the column transformer
    transformed_columns = []
    
    for name, transformer, features in transformers:
        if name == 'cat':
            # For OneHotEncoder, get the encoded feature names
            transformed_columns.extend(
                transformer.get_feature_names_out(features).tolist()
            )
        else:
            # For numerical transformers, use the original feature names
            transformed_columns.extend(features)
    
    transformed_df = pd.DataFrame(
        transformed_data,
        columns=transformed_columns
    )
    
    logger.info(f"Engineered features: {transformed_df.shape[1]} features created from {df.shape[1]} original features")
    
    return transformed_df, preprocessor