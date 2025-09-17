"""
Feature importance analysis module.

This module provides functions for analyzing and visualizing feature importance
using various methods including permutation importance, SHAP values, and model-specific
importance measures.
"""

import logging
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.inspection import permutation_importance
from sklearn.base import BaseEstimator

logger = logging.getLogger(__name__)

def get_feature_importance(
    model: BaseEstimator,
    X: pd.DataFrame,
    y: np.ndarray,
    method: str = "permutation",
    n_repeats: int = 10,
    random_state: int = 42
) -> pd.DataFrame:
    """
    Calculate feature importance using various methods.
    
    Parameters
    ----------
    model : BaseEstimator
        Trained scikit-learn model or compatible estimator
    X : pd.DataFrame
        Feature matrix
    y : np.ndarray
        Target values
    method : str, optional
        Method to use ('permutation', 'model', 'shap'), by default "permutation"
    n_repeats : int, optional
        Number of repeats for permutation importance, by default 10
    random_state : int, optional
        Random state for reproducibility, by default 42
        
    Returns
    -------
    pd.DataFrame
        DataFrame with feature importance scores, sorted by importance
    """
    feature_names = X.columns.tolist()
    
    # Permutation importance
    if method == "permutation":
        perm_importance = permutation_importance(
            model, X, y, n_repeats=n_repeats, random_state=random_state
        )
        
        importance_df = pd.DataFrame({
            'feature': feature_names,
            'importance': perm_importance.importances_mean,
            'std': perm_importance.importances_std
        })
        
    # Model-specific importance
    elif method == "model":
        # Check if the model has feature_importances_ attribute
        if hasattr(model, 'feature_importances_'):
            importance = model.feature_importances_
            
            importance_df = pd.DataFrame({
                'feature': feature_names,
                'importance': importance,
                'std': np.zeros_like(importance)  # No std for model-based importance
            })
        else:
            logger.warning(f"Model does not have feature_importances_ attribute, using permutation importance instead")
            return get_feature_importance(model, X, y, method="permutation", n_repeats=n_repeats, random_state=random_state)
            
    # SHAP values
    elif method == "shap":
        try:
            import shap
            
            # Create a SHAP explainer
            if hasattr(model, 'predict_proba'):
                explainer = shap.Explainer(model, X)
                shap_values = explainer(X)
                
                # For multi-class, take the mean absolute value across classes
                if len(shap_values.shape) > 2:
                    importance = np.abs(shap_values.values).mean(axis=(0, 2))
                else:
                    importance = np.abs(shap_values.values).mean(axis=0)
                
                importance_df = pd.DataFrame({
                    'feature': feature_names,
                    'importance': importance,
                    'std': np.zeros_like(importance)  # SHAP doesn't provide std
                })
            else:
                logger.warning("Model doesn't have predict_proba method, using permutation importance")
                return get_feature_importance(model, X, y, method="permutation", n_repeats=n_repeats, random_state=random_state)
                
        except ImportError:
            logger.warning("SHAP package not installed, using permutation importance instead")
            return get_feature_importance(model, X, y, method="permutation", n_repeats=n_repeats, random_state=random_state)
    else:
        logger.warning(f"Unknown importance method: {method}, using permutation importance")
        return get_feature_importance(model, X, y, method="permutation", n_repeats=n_repeats, random_state=random_state)
    
    # Sort by importance
    importance_df = importance_df.sort_values('importance', ascending=False)
    
    return importance_df

def plot_feature_importance(
    importance_df: pd.DataFrame,
    top_n: int = 20,
    figsize: Tuple[int, int] = (12, 10),
    title: str = "Feature Importance",
    show_std: bool = True,
    save_path: Optional[str] = None
) -> None:
    """
    Plot feature importance.
    
    Parameters
    ----------
    importance_df : pd.DataFrame
        DataFrame with feature importance from get_feature_importance function
    top_n : int, optional
        Number of top features to plot, by default 20
    figsize : Tuple[int, int], optional
        Figure size, by default (12, 10)
    title : str, optional
        Plot title, by default "Feature Importance"
    show_std : bool, optional
        Whether to show error bars, by default True
    save_path : Optional[str], optional
        Path to save the figure, by default None (don't save)
    """
    # Ensure we have feature, importance and std columns
    required_cols = ['feature', 'importance']
    if show_std:
        required_cols.append('std')
        
    if not all(col in importance_df.columns for col in required_cols):
        missing = [col for col in required_cols if col not in importance_df.columns]
        logger.warning(f"Missing columns in importance_df: {missing}")
        return
    
    # Get top N features
    df_plot = importance_df.head(top_n).copy()
    
    # Sort by importance for the plot (ascending for better visualization)
    df_plot = df_plot.sort_values('importance')
    
    # Create the plot
    plt.figure(figsize=figsize)
    
    if show_std and 'std' in df_plot.columns:
        plt.barh(df_plot['feature'], df_plot['importance'], xerr=df_plot['std'], 
                 color='skyblue', ecolor='black', capsize=5)
    else:
        plt.barh(df_plot['feature'], df_plot['importance'], color='skyblue')
    
    plt.xlabel('Importance')
    plt.ylabel('Feature')
    plt.title(title)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"Saved feature importance plot to {save_path}")
    
    plt.show()

def analyze_feature_correlations(
    df: pd.DataFrame,
    target_col: Optional[str] = None,
    top_n: int = 20,
    figsize: Tuple[int, int] = (14, 12),
    save_path: Optional[str] = None
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Analyze feature correlations with each other and with the target.
    
    Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing features and optionally target
    target_col : Optional[str], optional
        Name of target column, by default None (no target correlation)
    top_n : int, optional
        Number of top correlated features to return, by default 20
    figsize : Tuple[int, int], optional
        Figure size for correlation heatmap, by default (14, 12)
    save_path : Optional[str], optional
        Path to save the correlation heatmap, by default None
        
    Returns
    -------
    Tuple[pd.DataFrame, pd.DataFrame]
        Tuple of (feature correlation matrix, target correlations if target_col provided)
    """
    # Filter to only include numeric columns
    df_numeric = df.select_dtypes(include=['int64', 'float64'])
    
    if df_numeric.empty:
        logger.warning("No numeric columns found in dataframe")
        return pd.DataFrame(), pd.DataFrame()
    
    # Compute the correlation matrix
    corr_matrix = df_numeric.corr()
    
    # Get target correlations if target column provided
    target_corrs = pd.DataFrame()
    if target_col and target_col in df_numeric.columns:
        # Get correlations with target
        target_corrs = pd.DataFrame(
            corr_matrix[target_col].drop(target_col).sort_values(ascending=False)
        ).reset_index()
        target_corrs.columns = ['feature', 'correlation_with_target']
    
    # Plot correlation heatmap
    plt.figure(figsize=figsize)
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    sns.heatmap(corr_matrix, mask=mask, cmap='coolwarm', vmax=1, vmin=-1, center=0,
                annot=False, square=True, linewidths=.5, cbar_kws={"shrink": .5})
    plt.title('Feature Correlation Matrix')
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        logger.info(f"Saved correlation heatmap to {save_path}")
    
    plt.show()
    
    # Find highly correlated feature pairs
    corr_pairs = []
    for i in range(len(corr_matrix.columns)):
        for j in range(i+1, len(corr_matrix.columns)):
            corr_value = corr_matrix.iloc[i, j]
            if abs(corr_value) > 0.7:  # Threshold for high correlation
                corr_pairs.append({
                    'feature1': corr_matrix.columns[i],
                    'feature2': corr_matrix.columns[j],
                    'correlation': corr_value
                })
    
    high_corrs = pd.DataFrame(corr_pairs).sort_values('correlation', ascending=False)
    
    # Print highly correlated features
    if not high_corrs.empty:
        logger.info(f"Found {len(high_corrs)} highly correlated feature pairs (|r| > 0.7)")
        logger.info(high_corrs.head(top_n))
    
    return corr_matrix, target_corrs