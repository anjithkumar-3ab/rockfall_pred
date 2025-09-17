"""
Model evaluation module for rockfall prediction.

This module provides functions for evaluating model performance
using various metrics, cross-validation, and visualization tools.
"""

import logging
import os
from typing import Dict, List, Optional, Tuple, Union

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.base import BaseEstimator
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    mean_squared_error,
    mean_absolute_error,
    r2_score,
    classification_report,
    roc_curve,
    precision_recall_curve
)
from sklearn.model_selection import cross_val_score, learning_curve

logger = logging.getLogger(__name__)

def evaluate_regression_model(
    model: BaseEstimator,
    X: pd.DataFrame,
    y: np.ndarray,
    model_name: str = "Model"
) -> Dict[str, float]:
    """
    Evaluate a regression model using various metrics.
    
    Parameters
    ----------
    model : BaseEstimator
        Trained regression model
    X : pd.DataFrame
        Feature matrix
    y : np.ndarray
        True target values
    model_name : str, optional
        Name of the model for logging, by default "Model"
        
    Returns
    -------
    Dict[str, float]
        Dictionary of evaluation metrics
    """
    # Make predictions
    y_pred = model.predict(X)
    
    # Calculate metrics
    rmse = np.sqrt(mean_squared_error(y, y_pred))
    mae = mean_absolute_error(y, y_pred)
    r2 = r2_score(y, y_pred)
    
    # Calculate additional metrics
    mape = np.mean(np.abs((y - y_pred) / np.maximum(np.ones_like(y) * 1e-10, np.abs(y)))) * 100
    
    # Log results
    logger.info(f"{model_name} Regression Metrics:")
    logger.info(f"  RMSE: {rmse:.4f}")
    logger.info(f"  MAE: {mae:.4f}")
    logger.info(f"  R²: {r2:.4f}")
    logger.info(f"  MAPE: {mape:.2f}%")
    
    # Return metrics as dictionary
    return {
        'rmse': rmse,
        'mae': mae,
        'r2': r2,
        'mape': mape
    }

def evaluate_classification_model(
    model: BaseEstimator,
    X: pd.DataFrame,
    y: np.ndarray,
    model_name: str = "Model",
    threshold: float = 0.5
) -> Dict[str, float]:
    """
    Evaluate a classification model using various metrics.
    
    Parameters
    ----------
    model : BaseEstimator
        Trained classification model
    X : pd.DataFrame
        Feature matrix
    y : np.ndarray
        True class labels
    model_name : str, optional
        Name of the model for logging, by default "Model"
    threshold : float, optional
        Probability threshold for binary classification, by default 0.5
        
    Returns
    -------
    Dict[str, float]
        Dictionary of evaluation metrics
    """
    # Make predictions
    y_pred = model.predict(X)
    
    # Check if the model has predict_proba method
    has_predict_proba = hasattr(model, 'predict_proba') and callable(getattr(model, 'predict_proba'))
    
    if has_predict_proba:
        y_prob = model.predict_proba(X)
        
        # For binary classification, get the positive class probability
        if len(np.unique(y)) == 2:
            y_prob = y_prob[:, 1]
    
    # Calculate metrics
    accuracy = accuracy_score(y, y_pred)
    
    # Get number of classes
    n_classes = len(np.unique(y))
    
    # Binary classification metrics
    if n_classes == 2:
        precision = precision_score(y, y_pred)
        recall = recall_score(y, y_pred)
        f1 = f1_score(y, y_pred)
        
        # ROC AUC score (if predict_proba is available)
        auc = roc_auc_score(y, y_prob) if has_predict_proba else None
        
        # Log results
        logger.info(f"{model_name} Binary Classification Metrics:")
        logger.info(f"  Accuracy: {accuracy:.4f}")
        logger.info(f"  Precision: {precision:.4f}")
        logger.info(f"  Recall: {recall:.4f}")
        logger.info(f"  F1 Score: {f1:.4f}")
        if auc is not None:
            logger.info(f"  ROC AUC: {auc:.4f}")
        
        # Return metrics as dictionary
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1
        }
        if auc is not None:
            metrics['roc_auc'] = auc
    else:
        # Multi-class metrics
        precision = precision_score(y, y_pred, average='weighted')
        recall = recall_score(y, y_pred, average='weighted')
        f1 = f1_score(y, y_pred, average='weighted')
        
        # Log results
        logger.info(f"{model_name} Multi-class Classification Metrics:")
        logger.info(f"  Accuracy: {accuracy:.4f}")
        logger.info(f"  Weighted Precision: {precision:.4f}")
        logger.info(f"  Weighted Recall: {recall:.4f}")
        logger.info(f"  Weighted F1 Score: {f1:.4f}")
        
        # Return metrics as dictionary
        metrics = {
            'accuracy': accuracy,
            'weighted_precision': precision,
            'weighted_recall': recall,
            'weighted_f1': f1
        }
    
    return metrics

def plot_regression_results(
    model: BaseEstimator,
    X: pd.DataFrame,
    y: np.ndarray,
    model_name: str = "Model",
    save_dir: Optional[str] = None
) -> None:
    """
    Plot regression model results including predicted vs actual and residuals.
    
    Parameters
    ----------
    model : BaseEstimator
        Trained regression model
    X : pd.DataFrame
        Feature matrix
    y : np.ndarray
        True target values
    model_name : str, optional
        Name of the model for plot titles and filenames, by default "Model"
    save_dir : Optional[str], optional
        Directory to save plots, by default None (don't save)
    """
    # Make predictions
    y_pred = model.predict(X)
    
    # Create a figure with two subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    
    # Predicted vs Actual plot
    ax1.scatter(y, y_pred, alpha=0.5)
    ax1.plot([y.min(), y.max()], [y.min(), y.max()], 'r--')
    ax1.set_xlabel('Actual Values')
    ax1.set_ylabel('Predicted Values')
    ax1.set_title(f'{model_name}: Predicted vs Actual')
    
    # Residuals plot
    residuals = y - y_pred
    ax2.scatter(y_pred, residuals, alpha=0.5)
    ax2.axhline(y=0, color='r', linestyle='--')
    ax2.set_xlabel('Predicted Values')
    ax2.set_ylabel('Residuals')
    ax2.set_title(f'{model_name}: Residuals Plot')
    
    plt.tight_layout()
    
    if save_dir:
        os.makedirs(save_dir, exist_ok=True)
        plt.savefig(os.path.join(save_dir, f'{model_name.lower().replace(" ", "_")}_regression_plots.png'), dpi=300)
    
    plt.show()

def plot_classification_results(
    model: BaseEstimator,
    X: pd.DataFrame,
    y: np.ndarray,
    model_name: str = "Model",
    save_dir: Optional[str] = None
) -> None:
    """
    Plot classification model results including confusion matrix, ROC curve, etc.
    
    Parameters
    ----------
    model : BaseEstimator
        Trained classification model
    X : pd.DataFrame
        Feature matrix
    y : np.ndarray
        True class labels
    model_name : str, optional
        Name of the model for plot titles and filenames, by default "Model"
    save_dir : Optional[str], optional
        Directory to save plots, by default None (don't save)
    """
    # Make predictions
    y_pred = model.predict(X)
    
    # Get number of classes
    classes = np.unique(y)
    n_classes = len(classes)
    
    # Check if the model has predict_proba method
    has_predict_proba = hasattr(model, 'predict_proba') and callable(getattr(model, 'predict_proba'))
    
    # Plot confusion matrix
    plt.figure(figsize=(8, 6))
    cm = confusion_matrix(y, y_pred)
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=classes, yticklabels=classes)
    plt.xlabel('Predicted Labels')
    plt.ylabel('True Labels')
    plt.title(f'{model_name}: Confusion Matrix')
    
    if save_dir:
        os.makedirs(save_dir, exist_ok=True)
        plt.savefig(os.path.join(save_dir, f'{model_name.lower().replace(" ", "_")}_confusion_matrix.png'), dpi=300)
    
    plt.show()
    
    # If it's binary classification and model has predict_proba, plot ROC curve
    if n_classes == 2 and has_predict_proba:
        y_prob = model.predict_proba(X)[:, 1]
        
        plt.figure(figsize=(8, 6))
        
        # ROC curve
        fpr, tpr, _ = roc_curve(y, y_prob)
        roc_auc = roc_auc_score(y, y_prob)
        
        plt.plot(fpr, tpr, label=f'AUC = {roc_auc:.4f}')
        plt.plot([0, 1], [0, 1], 'k--')
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title(f'{model_name}: ROC Curve')
        plt.legend(loc='lower right')
        
        if save_dir:
            plt.savefig(os.path.join(save_dir, f'{model_name.lower().replace(" ", "_")}_roc_curve.png'), dpi=300)
        
        plt.show()
        
        # Precision-Recall curve
        plt.figure(figsize=(8, 6))
        precision, recall, _ = precision_recall_curve(y, y_prob)
        
        plt.plot(recall, precision)
        plt.xlabel('Recall')
        plt.ylabel('Precision')
        plt.title(f'{model_name}: Precision-Recall Curve')
        
        if save_dir:
            plt.savefig(os.path.join(save_dir, f'{model_name.lower().replace(" ", "_")}_pr_curve.png'), dpi=300)
        
        plt.show()

def plot_learning_curve(
    model: BaseEstimator,
    X: pd.DataFrame,
    y: np.ndarray,
    model_name: str = "Model",
    cv: int = 5,
    train_sizes: np.ndarray = np.linspace(0.1, 1.0, 5),
    save_dir: Optional[str] = None
) -> None:
    """
    Plot learning curves for a model to diagnose bias-variance tradeoff.
    
    Parameters
    ----------
    model : BaseEstimator
        Trained model
    X : pd.DataFrame
        Feature matrix
    y : np.ndarray
        Target values
    model_name : str, optional
        Name of the model for plot titles and filenames, by default "Model"
    cv : int, optional
        Number of cross-validation folds, by default 5
    train_sizes : np.ndarray, optional
        Relative or absolute training set sizes, by default np.linspace(0.1, 1.0, 5)
    save_dir : Optional[str], optional
        Directory to save plots, by default None (don't save)
    """
    plt.figure(figsize=(10, 6))
    
    # Get training and test scores for different training set sizes
    train_sizes, train_scores, test_scores = learning_curve(
        model, X, y, cv=cv, train_sizes=train_sizes, n_jobs=-1,
        scoring='neg_mean_squared_error' if len(np.unique(y)) > 10 else 'accuracy'
    )
    
    # Calculate mean and std for train and test scores
    train_scores_mean = -np.mean(train_scores, axis=1) if len(np.unique(y)) > 10 else np.mean(train_scores, axis=1)
    train_scores_std = np.std(train_scores, axis=1)
    test_scores_mean = -np.mean(test_scores, axis=1) if len(np.unique(y)) > 10 else np.mean(test_scores, axis=1)
    test_scores_std = np.std(test_scores, axis=1)
    
    # Plot the results
    plt.grid()
    plt.fill_between(train_sizes, train_scores_mean - train_scores_std,
                     train_scores_mean + train_scores_std, alpha=0.1, color="r")
    plt.fill_between(train_sizes, test_scores_mean - test_scores_std,
                     test_scores_mean + test_scores_std, alpha=0.1, color="g")
    plt.plot(train_sizes, train_scores_mean, 'o-', color="r", label="Training score")
    plt.plot(train_sizes, test_scores_mean, 'o-', color="g", label="Cross-validation score")
    
    plt.title(f"{model_name}: Learning Curve")
    plt.xlabel("Training examples")
    plt.ylabel("Score" if len(np.unique(y)) <= 10 else "Mean Squared Error")
    plt.legend(loc="best")
    
    if save_dir:
        os.makedirs(save_dir, exist_ok=True)
        plt.savefig(os.path.join(save_dir, f'{model_name.lower().replace(" ", "_")}_learning_curve.png'), dpi=300)
    
    plt.show()

def cross_validate_model(
    model: BaseEstimator,
    X: pd.DataFrame,
    y: np.ndarray,
    task_type: str = "regression",
    cv: int = 5,
    model_name: str = "Model"
) -> Dict[str, float]:
    """
    Perform cross-validation on a model and return average performance metrics.
    
    Parameters
    ----------
    model : BaseEstimator
        Model to cross-validate
    X : pd.DataFrame
        Feature matrix
    y : np.ndarray
        Target values
    task_type : str, optional
        Type of task ('regression' or 'classification'), by default "regression"
    cv : int, optional
        Number of cross-validation folds, by default 5
    model_name : str, optional
        Name of the model for logging, by default "Model"
        
    Returns
    -------
    Dict[str, float]
        Dictionary of average metrics across CV folds
    """
    if task_type == "regression":
        # Regression metrics
        scoring = ['neg_mean_squared_error', 'neg_mean_absolute_error', 'r2']
        
        # Cross-validate with multiple scoring metrics
        scores = {}
        for scoring_metric in scoring:
            cv_scores = cross_val_score(model, X, y, cv=cv, scoring=scoring_metric, n_jobs=-1)
            scores[scoring_metric] = cv_scores
        
        # Convert negative MSE to RMSE
        rmse_scores = np.sqrt(-scores['neg_mean_squared_error'])
        mae_scores = -scores['neg_mean_absolute_error']
        r2_scores = scores['r2']
        
        # Log results
        logger.info(f"{model_name} Cross-Validation Results (CV={cv}):")
        logger.info(f"  RMSE: {rmse_scores.mean():.4f} (±{rmse_scores.std():.4f})")
        logger.info(f"  MAE: {mae_scores.mean():.4f} (±{mae_scores.std():.4f})")
        logger.info(f"  R²: {r2_scores.mean():.4f} (±{r2_scores.std():.4f})")
        
        # Return metrics as dictionary
        return {
            'rmse_mean': rmse_scores.mean(),
            'rmse_std': rmse_scores.std(),
            'mae_mean': mae_scores.mean(),
            'mae_std': mae_scores.std(),
            'r2_mean': r2_scores.mean(),
            'r2_std': r2_scores.std()
        }
    elif task_type == "classification":
        # Classification metrics
        n_classes = len(np.unique(y))
        
        if n_classes == 2:
            # Binary classification
            scoring = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
        else:
            # Multi-class classification
            scoring = ['accuracy', 'precision_weighted', 'recall_weighted', 'f1_weighted']
        
        # Cross-validate with multiple scoring metrics
        scores = {}
        for scoring_metric in scoring:
            cv_scores = cross_val_score(model, X, y, cv=cv, scoring=scoring_metric, n_jobs=-1)
            scores[scoring_metric] = cv_scores
        
        # Log results
        logger.info(f"{model_name} Cross-Validation Results (CV={cv}):")
        for metric, cv_scores in scores.items():
            logger.info(f"  {metric}: {cv_scores.mean():.4f} (±{cv_scores.std():.4f})")
        
        # Return metrics as dictionary
        return {f"{metric}_mean": scores[metric].mean() for metric in scoring}
    else:
        raise ValueError(f"Unknown task_type: {task_type}. Use 'regression' or 'classification'.")

def evaluate_model(
    model: BaseEstimator,
    X: pd.DataFrame,
    y: np.ndarray,
    task_type: str = "regression",
    model_name: str = "Model",
    plot_results: bool = True,
    save_dir: Optional[str] = None
) -> Dict[str, float]:
    """
    Comprehensive model evaluation including metrics and visualization.
    
    Parameters
    ----------
    model : BaseEstimator
        Trained model
    X : pd.DataFrame
        Feature matrix
    y : np.ndarray
        Target values
    task_type : str, optional
        Type of task ('regression' or 'classification'), by default "regression"
    model_name : str, optional
        Name of the model for logging and plots, by default "Model"
    plot_results : bool, optional
        Whether to generate plots, by default True
    save_dir : Optional[str], optional
        Directory to save plots, by default None (don't save)
        
    Returns
    -------
    Dict[str, float]
        Dictionary of evaluation metrics
    """
    # Calculate metrics
    if task_type == "regression":
        metrics = evaluate_regression_model(model, X, y, model_name)
        
        if plot_results:
            plot_regression_results(model, X, y, model_name, save_dir)
    elif task_type == "classification":
        metrics = evaluate_classification_model(model, X, y, model_name)
        
        if plot_results:
            plot_classification_results(model, X, y, model_name, save_dir)
    else:
        raise ValueError(f"Unknown task_type: {task_type}. Use 'regression' or 'classification'.")
    
    # Plot learning curve
    if plot_results:
        plot_learning_curve(model, X, y, model_name, save_dir=save_dir)
    
    return metrics

def compare_models(
    models: Dict[str, BaseEstimator],
    X: pd.DataFrame,
    y: np.ndarray,
    task_type: str = "regression",
    plot_results: bool = True,
    save_dir: Optional[str] = None
) -> pd.DataFrame:
    """
    Compare multiple models on the same dataset.
    
    Parameters
    ----------
    models : Dict[str, BaseEstimator]
        Dictionary mapping model names to trained models
    X : pd.DataFrame
        Feature matrix
    y : np.ndarray
        Target values
    task_type : str, optional
        Type of task ('regression' or 'classification'), by default "regression"
    plot_results : bool, optional
        Whether to generate plots, by default True
    save_dir : Optional[str], optional
        Directory to save plots, by default None (don't save)
        
    Returns
    -------
    pd.DataFrame
        DataFrame comparing model performance
    """
    results = {}
    
    for model_name, model in models.items():
        logger.info(f"Evaluating {model_name}...")
        metrics = evaluate_model(model, X, y, task_type, model_name, plot_results, save_dir)
        results[model_name] = metrics
    
    # Convert to DataFrame for easy comparison
    results_df = pd.DataFrame.from_dict(results, orient='index')
    
    # Sort by the primary metric (first column)
    primary_metric = results_df.columns[0]
    ascending = not (task_type == "regression")  # Lower is better for regression, higher for classification
    results_df = results_df.sort_values(by=primary_metric, ascending=ascending)
    
    logger.info(f"Model Comparison Results (sorted by {primary_metric}):")
    logger.info("\n" + results_df.to_string())
    
    return results_df