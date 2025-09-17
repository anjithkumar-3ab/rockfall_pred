"""
Environment setup and validation utility.

This module provides functions to check and install required dependencies for 
the rockfall prediction project.
"""

import importlib
import logging
import os
import subprocess
import sys
from typing import Dict, List, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

# Define required packages with versions
REQUIRED_PACKAGES = {
    'numpy': '>=1.20.0',
    'pandas': '>=1.3.0',
    'scikit-learn': '>=1.0.0',
    'xgboost': '>=1.5.0',
    'matplotlib': '>=3.4.0',
    'seaborn': '>=0.11.0',
    'joblib': '>=1.1.0'
}

def check_package(package_name: str, required_version: str = None) -> Tuple[bool, str]:
    """
    Check if a Python package is installed and meets the version requirement.
    
    Parameters
    ----------
    package_name : str
        Name of the package to check
    required_version : str, optional
        Version requirement string (e.g., '>=1.0.0'), by default None
        
    Returns
    -------
    Tuple[bool, str]
        Tuple of (is_installed, version_string)
    """
    try:
        module = importlib.import_module(package_name)
        
        # Handle special cases where package name differs from import name
        if package_name == 'scikit-learn':
            package_name = 'sklearn'
        
        version = getattr(module, '__version__', 'unknown')
        
        # Check version requirement if provided
        if required_version and version != 'unknown':
            import pkg_resources
            
            try:
                pkg_resources.require(f"{package_name}{required_version}")
                return True, version
            except pkg_resources.VersionConflict:
                return False, version
        
        return True, version
    except ImportError:
        return False, 'not installed'

def check_environment() -> Dict[str, Tuple[bool, str]]:
    """
    Check if all required packages are installed.
    
    Returns
    -------
    Dict[str, Tuple[bool, str]]
        Dictionary of package names to (is_installed, version_string) tuples
    """
    logger.info("Checking Python environment...")
    
    # Check Python version
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    logger.info(f"Python version: {python_version}")
    
    # Check required packages
    results = {}
    missing_packages = []
    
    for package, version_req in REQUIRED_PACKAGES.items():
        is_installed, version = check_package(package, version_req)
        results[package] = (is_installed, version)
        
        if is_installed:
            logger.info(f"{package} {version} - OK")
        else:
            logger.warning(f"{package} {version} - MISSING or VERSION MISMATCH")
            missing_packages.append(f"{package}{version_req}")
    
    # Provide installation command if packages are missing
    if missing_packages:
        logger.warning(
            f"Missing required packages. Install them using:\n"
            f"pip install {' '.join(missing_packages)}"
        )
    else:
        logger.info("All required packages are installed!")
    
    return results

def install_packages(packages: List[str] = None) -> bool:
    """
    Install required packages.
    
    Parameters
    ----------
    packages : List[str], optional
        List of packages to install. If None, all required packages will be installed.
        
    Returns
    -------
    bool
        True if installation was successful, False otherwise
    """
    if packages is None:
        packages = [f"{pkg}{ver}" for pkg, ver in REQUIRED_PACKAGES.items()]
    
    logger.info(f"Installing packages: {', '.join(packages)}")
    
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install"] + packages)
        logger.info("Package installation complete!")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to install packages: {e}")
        return False

def prepare_environment() -> bool:
    """
    Check and prepare the environment for the rockfall prediction project.
    
    Returns
    -------
    bool
        True if the environment is ready, False otherwise
    """
    # Check current environment
    results = check_environment()
    
    # Identify missing or version-mismatched packages
    missing_packages = [
        f"{pkg}{REQUIRED_PACKAGES[pkg]}"
        for pkg, (installed, _) in results.items()
        if not installed
    ]
    
    # Install missing packages
    if missing_packages:
        logger.info("Installing missing packages...")
        return install_packages(missing_packages)
    
    return True

def create_project_structure():
    """
    Create the project directory structure if it doesn't exist.
    """
    directories = [
        "data",
        "data/raw",
        "data/processed",
        "models",
        "outputs",
        "notebooks"
    ]
    
    logger.info("Creating project directory structure...")
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"Created directory: {directory}")
    
    logger.info("Project structure created successfully!")

def setup_project():
    """
    Set up the rockfall prediction project environment.
    """
    logger.info("Setting up rockfall prediction project environment...")
    
    # Create project structure
    create_project_structure()
    
    # Check and prepare environment
    if prepare_environment():
        logger.info("Environment setup complete! The project is ready to use.")
    else:
        logger.error(
            "Environment setup failed. Please install the required packages manually:\n"
            f"pip install {' '.join([f'{pkg}{ver}' for pkg, ver in REQUIRED_PACKAGES.items()])}"
        )

if __name__ == "__main__":
    setup_project()