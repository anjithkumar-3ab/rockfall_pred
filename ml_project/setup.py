from setuptools import find_packages, setup

setup(
    name="rockfall_prediction",
    version="0.1.0",
    description="Machine learning models for rockfall and landslide prediction",
    author="Rockfall Team",
    author_email="team@rockfallpred.com",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "numpy>=1.22.0",
        "pandas>=1.4.0",
        "scikit-learn>=1.0.2",
        "xgboost>=1.5.0",
        "joblib>=1.1.0",
        "matplotlib>=3.5.0",
        "seaborn>=0.11.2",
        "tqdm>=4.62.3"
    ],
    extras_require={
        "dev": [
            "pytest>=6.2.5",
            "flake8>=4.0.1",
            "black>=22.1.0",
            "isort>=5.10.1"
        ],
    },
)