"""
Model training module for rockfall prediction.

This module provides functions for training different machine learning models
for rockfall prediction, including XGBoost, Random Forest, and SVM models.
"""

import logging
import time
from typing import Dict, List, Optional, Tuple, Union, Any

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.svm import SVC, SVR
from sklearn.model_selection import RandomizedSearchCV, GridSearchCV
from xgboost import XGBClassifier, XGBRegressor

logger = logging.getLogger(__name__)

def train_xgboost_model(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    task_type: str = "regression",
    tune_hyperparams: bool = True,
    param_grid: Optional[Dict] = None,
    n_iter: int = 50,
    cv: int = 5,
    random_state: int = 42,
    early_stopping_rounds: int = 10,
    verbose: int = 1
) -> Tuple[Union[XGBRegressor, XGBClassifier], Dict]:
    """
    Train an XGBoost model for regression or classification with hyperparameter tuning.
    
    Parameters
    ----------
    X_train : pd.DataFrame
        Training features
    y_train : np.ndarray
        Training targets
    task_type : str, optional
        Type of task ('regression' or 'classification'), by default "regression"
    tune_hyperparams : bool, optional
        Whether to tune hyperparameters, by default True
    param_grid : Optional[Dict], optional
        Custom parameter grid for tuning, by default None (use default grid)
    n_iter : int, optional
        Number of parameter settings sampled, by default 50
    cv : int, optional
        Number of cross-validation folds, by default 5
    random_state : int, optional
        Random state for reproducibility, by default 42
    early_stopping_rounds : int, optional
        Number of rounds for early stopping, by default 10
    verbose : int, optional
        Verbosity level, by default 1
        
    Returns
    -------
    Tuple[Union[XGBRegressor, XGBClassifier], Dict]
        Tuple of (trained model, best parameters)
    """
    start_time = time.time()
    logger.info(f"Starting XGBoost {task_type} model training")
    
    # Determine if we need a classifier or regressor
    if task_type == "regression":
        model_class = XGBRegressor
        eval_metric = "rmse"
    elif task_type == "classification":
        model_class = XGBClassifier
        eval_metric = "logloss"
    else:
        raise ValueError(f"Unknown task_type: {task_type}. Use 'regression' or 'classification'.")
    
    # Set up default parameter grid if not provided
    if param_grid is None:
        param_grid = {
            'learning_rate': [0.01, 0.05, 0.1, 0.2],
            'max_depth': [3, 4, 5, 6, 8],
            'min_child_weight': [1, 3, 5, 7],
            'subsample': [0.6, 0.7, 0.8, 0.9, 1.0],
            'colsample_bytree': [0.6, 0.7, 0.8, 0.9, 1.0],
            'gamma': [0, 0.1, 0.2, 0.3],
            'n_estimators': [100, 200, 300, 500]
        }
        
        # Add classification-specific parameters
        if task_type == "classification":
            param_grid.update({
                'scale_pos_weight': [1, 3, 5] # for imbalanced datasets
            })
    
    # Initialize base model with common parameters
    base_model = model_class(
        random_state=random_state,
        verbosity=0 if verbose == 0 else 1,
        objective='binary:logistic' if task_type == "classification" else 'reg:squarederror',
        eval_metric=eval_metric
    )
    
    if tune_hyperparams:
        # Use randomized search for efficiency
        search = RandomizedSearchCV(
            base_model,
            param_distributions=param_grid,
            n_iter=n_iter,
            cv=cv,
            random_state=random_state,
            verbose=verbose,
            n_jobs=-1,  # Use all available cores
            scoring='neg_log_loss' if task_type == "classification" else 'neg_root_mean_squared_error'
        )
        
        # Fit the search
        search.fit(
            X_train, y_train,
            early_stopping_rounds=early_stopping_rounds,
            eval_set=[(X_train, y_train)]  # Use a validation set in practice
        )
        
        # Get the best model and parameters
        best_model = search.best_estimator_
        best_params = search.best_params_
        
        logger.info(f"Best {task_type} parameters: {best_params}")
        logger.info(f"Best CV score: {search.best_score_:.4f}")
    else:
        # Just fit the model with default parameters
        best_model = base_model
        best_model.fit(
            X_train, y_train,
            early_stopping_rounds=early_stopping_rounds,
            eval_set=[(X_train, y_train)]
        )
        best_params = best_model.get_params()
    
    elapsed_time = time.time() - start_time
    logger.info(f"XGBoost {task_type} training completed in {elapsed_time:.2f} seconds")
    
    return best_model, best_params

def train_random_forest_model(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    task_type: str = "regression",
    tune_hyperparams: bool = True,
    param_grid: Optional[Dict] = None,
    n_iter: int = 50,
    cv: int = 5,
    random_state: int = 42,
    verbose: int = 1
) -> Tuple[Union[RandomForestRegressor, RandomForestClassifier], Dict]:
    """
    Train a Random Forest model for regression or classification with hyperparameter tuning.
    
    Parameters
    ----------
    X_train : pd.DataFrame
        Training features
    y_train : np.ndarray
        Training targets
    task_type : str, optional
        Type of task ('regression' or 'classification'), by default "regression"
    tune_hyperparams : bool, optional
        Whether to tune hyperparameters, by default True
    param_grid : Optional[Dict], optional
        Custom parameter grid for tuning, by default None (use default grid)
    n_iter : int, optional
        Number of parameter settings sampled, by default 50
    cv : int, optional
        Number of cross-validation folds, by default 5
    random_state : int, optional
        Random state for reproducibility, by default 42
    verbose : int, optional
        Verbosity level, by default 1
        
    Returns
    -------
    Tuple[Union[RandomForestRegressor, RandomForestClassifier], Dict]
        Tuple of (trained model, best parameters)
    """
    start_time = time.time()
    logger.info(f"Starting Random Forest {task_type} model training")
    
    # Determine if we need a classifier or regressor
    if task_type == "regression":
        model_class = RandomForestRegressor
    elif task_type == "classification":
        model_class = RandomForestClassifier
    else:
        raise ValueError(f"Unknown task_type: {task_type}. Use 'regression' or 'classification'.")
    
    # Set up default parameter grid if not provided
    if param_grid is None:
        param_grid = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [None, 10, 20, 30],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4],
            'max_features': ['sqrt', 'log2', None],
            'bootstrap': [True, False]
        }
        
        # Add classification-specific parameters
        if task_type == "classification":
            param_grid.update({
                'class_weight': ['balanced', 'balanced_subsample', None]
            })
    
    # Initialize base model
    base_model = model_class(
        random_state=random_state,
        verbose=verbose
    )
    
    if tune_hyperparams:
        # Use randomized search for efficiency
        search = RandomizedSearchCV(
            base_model,
            param_distributions=param_grid,
            n_iter=n_iter,
            cv=cv,
            random_state=random_state,
            verbose=verbose,
            n_jobs=-1,  # Use all available cores
            scoring='accuracy' if task_type == "classification" else 'neg_root_mean_squared_error'
        )
        
        # Fit the search
        search.fit(X_train, y_train)
        
        # Get the best model and parameters
        best_model = search.best_estimator_
        best_params = search.best_params_
        
        logger.info(f"Best {task_type} parameters: {best_params}")
        logger.info(f"Best CV score: {search.best_score_:.4f}")
    else:
        # Just fit the model with default parameters
        best_model = base_model
        best_model.fit(X_train, y_train)
        best_params = best_model.get_params()
    
    elapsed_time = time.time() - start_time
    logger.info(f"Random Forest {task_type} training completed in {elapsed_time:.2f} seconds")
    
    return best_model, best_params

def train_svm_model(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    task_type: str = "regression",
    tune_hyperparams: bool = True,
    param_grid: Optional[Dict] = None,
    cv: int = 5,
    random_state: int = 42,
    verbose: int = 1
) -> Tuple[Union[SVR, SVC], Dict]:
    """
    Train an SVM model for regression or classification with hyperparameter tuning.
    
    Parameters
    ----------
    X_train : pd.DataFrame
        Training features
    y_train : np.ndarray
        Training targets
    task_type : str, optional
        Type of task ('regression' or 'classification'), by default "regression"
    tune_hyperparams : bool, optional
        Whether to tune hyperparameters, by default True
    param_grid : Optional[Dict], optional
        Custom parameter grid for tuning, by default None (use default grid)
    cv : int, optional
        Number of cross-validation folds, by default 5
    random_state : int, optional
        Random state for reproducibility, by default 42
    verbose : int, optional
        Verbosity level, by default 1
        
    Returns
    -------
    Tuple[Union[SVR, SVC], Dict]
        Tuple of (trained model, best parameters)
    """
    start_time = time.time()
    logger.info(f"Starting SVM {task_type} model training")
    
    # Check dataset size - SVM training can be slow on large datasets
    n_samples = X_train.shape[0]
    if n_samples > 10000:
        logger.warning(f"SVM training on large dataset ({n_samples} samples). This may be slow.")
    
    # Determine if we need a classifier or regressor
    if task_type == "regression":
        model_class = SVR
    elif task_type == "classification":
        model_class = SVC
    else:
        raise ValueError(f"Unknown task_type: {task_type}. Use 'regression' or 'classification'.")
    
    # Set up default parameter grid if not provided
    if param_grid is None:
        param_grid = {
            'C': [0.1, 1, 10, 100],
            'gamma': ['scale', 'auto', 0.1, 0.01, 0.001],
            'kernel': ['linear', 'rbf', 'poly']
        }
        
        # Add classification-specific parameters
        if task_type == "classification":
            param_grid.update({
                'probability': [True],  # Enable probability estimates
                'class_weight': ['balanced', None]
            })
    
    # Initialize base model
    base_model = model_class(
        random_state=random_state if task_type == "classification" else None,
        verbose=True if verbose > 0 else False
    )
    
    if tune_hyperparams:
        # Use grid search for SVM as parameter space is smaller
        search = GridSearchCV(
            base_model,
            param_grid=param_grid,
            cv=cv,
            verbose=verbose,
            n_jobs=-1,  # Use all available cores
            scoring='accuracy' if task_type == "classification" else 'neg_root_mean_squared_error'
        )
        
        # Fit the search
        search.fit(X_train, y_train)
        
        # Get the best model and parameters
        best_model = search.best_estimator_
        best_params = search.best_params_
        
        logger.info(f"Best {task_type} parameters: {best_params}")
        logger.info(f"Best CV score: {search.best_score_:.4f}")
    else:
        # Just fit the model with default parameters
        best_model = base_model
        best_model.fit(X_train, y_train)
        best_params = best_model.get_params()
    
    elapsed_time = time.time() - start_time
    logger.info(f"SVM {task_type} training completed in {elapsed_time:.2f} seconds")
    
    return best_model, best_params

def train_model(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    model_type: str = "xgboost",
    task_type: str = "regression",
    tune_hyperparams: bool = True,
    param_grid: Optional[Dict] = None,
    cv: int = 5,
    random_state: int = 42,
    verbose: int = 1
) -> Tuple[BaseEstimator, Dict]:
    """
    Train a model using the specified algorithm and task type.
    
    Parameters
    ----------
    X_train : pd.DataFrame
        Training features
    y_train : np.ndarray
        Training targets
    model_type : str, optional
        Type of model to train ('xgboost', 'random_forest', 'svm'), by default "xgboost"
    task_type : str, optional
        Type of task ('regression' or 'classification'), by default "regression"
    tune_hyperparams : bool, optional
        Whether to tune hyperparameters, by default True
    param_grid : Optional[Dict], optional
        Custom parameter grid for tuning, by default None
    cv : int, optional
        Number of cross-validation folds, by default 5
    random_state : int, optional
        Random state for reproducibility, by default 42
    verbose : int, optional
        Verbosity level, by default 1
        
    Returns
    -------
    Tuple[BaseEstimator, Dict]
        Tuple of (trained model, best parameters)
    """
    # Select the appropriate training function based on model type
    if model_type == "xgboost":
        return train_xgboost_model(
            X_train, y_train, task_type, tune_hyperparams, param_grid, 
            cv=cv, random_state=random_state, verbose=verbose
        )
    elif model_type == "random_forest":
        return train_random_forest_model(
            X_train, y_train, task_type, tune_hyperparams, param_grid, 
            cv=cv, random_state=random_state, verbose=verbose
        )
    elif model_type == "svm":
        return train_svm_model(
            X_train, y_train, task_type, tune_hyperparams, param_grid, 
            cv=cv, random_state=random_state, verbose=verbose
        )
    else:
        raise ValueError(f"Unknown model_type: {model_type}. Use 'xgboost', 'random_forest', or 'svm'.")

def train_multiple_models(
    X_train: pd.DataFrame,
    y_train: np.ndarray,
    model_types: List[str] = ["xgboost", "random_forest", "svm"],
    task_type: str = "regression",
    tune_hyperparams: bool = True,
    cv: int = 5,
    random_state: int = 42,
    verbose: int = 1
) -> Dict[str, Tuple[BaseEstimator, Dict]]:
    """
    Train multiple models for comparison.
    
    Parameters
    ----------
    X_train : pd.DataFrame
        Training features
    y_train : np.ndarray
        Training targets
    model_types : List[str], optional
        Types of models to train, by default ["xgboost", "random_forest", "svm"]
    task_type : str, optional
        Type of task ('regression' or 'classification'), by default "regression"
    tune_hyperparams : bool, optional
        Whether to tune hyperparameters, by default True
    cv : int, optional
        Number of cross-validation folds, by default 5
    random_state : int, optional
        Random state for reproducibility, by default 42
    verbose : int, optional
        Verbosity level, by default 1
        
    Returns
    -------
    Dict[str, Tuple[BaseEstimator, Dict]]
        Dictionary mapping model types to (trained model, best parameters)
    """
    results = {}
    
    for model_type in model_types:
        logger.info(f"Training {model_type} model...")
        
        model, params = train_model(
            X_train, y_train, model_type, task_type, tune_hyperparams,
            cv=cv, random_state=random_state, verbose=verbose
        )
        
        results[model_type] = (model, params)
    
    return results

def train_multiple_targets(
    X_train: pd.DataFrame,
    y_dict: Dict[str, np.ndarray],
    model_type: str = "xgboost",
    task_types: Optional[Dict[str, str]] = None,
    tune_hyperparams: bool = True,
    cv: int = 5,
    random_state: int = 42,
    verbose: int = 1
) -> Dict[str, Tuple[BaseEstimator, Dict]]:
    """
    Train models for multiple target variables.
    
    Parameters
    ----------
    X_train : pd.DataFrame
        Training features
    y_dict : Dict[str, np.ndarray]
        Dictionary mapping target names to target arrays
    model_type : str, optional
        Type of model to train, by default "xgboost"
    task_types : Optional[Dict[str, str]], optional
        Dictionary mapping target names to task types, by default None (all regression)
    tune_hyperparams : bool, optional
        Whether to tune hyperparameters, by default True
    cv : int, optional
        Number of cross-validation folds, by default 5
    random_state : int, optional
        Random state for reproducibility, by default 42
    verbose : int, optional
        Verbosity level, by default 1
        
    Returns
    -------
    Dict[str, Tuple[BaseEstimator, Dict]]
        Dictionary mapping target names to (trained model, best parameters)
    """
    results = {}
    
    # Set default task types if not provided
    if task_types is None:
        task_types = {target_name: "regression" for target_name in y_dict.keys()}
    
    for target_name, y_train in y_dict.items():
        logger.info(f"Training {model_type} model for target: {target_name}")
        
        # Get task type for this target
        task_type = task_types.get(target_name, "regression")
        
        model, params = train_model(
            X_train, y_train, model_type, task_type, tune_hyperparams,
            cv=cv, random_state=random_state, verbose=verbose
        )
        
        results[target_name] = (model, params)
    
    return results

def update_model_metadata(model: Any, metadata: Dict) -> Any:
    """
    Attach metadata to a model object for documentation and tracking.
    
    Parameters
    ----------
    model : Any
        Trained model object
    metadata : Dict
        Dictionary of metadata to attach to the model
        
    Returns
    -------
    Any
        Model with metadata attached
    """
    # Use __dict__ to attach metadata to the model object
    for key, value in metadata.items():
        if not hasattr(model, key):
            setattr(model, key, value)
    
    return model