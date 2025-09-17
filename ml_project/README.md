# Rockfall Prediction ML Project

This project implements machine learning models for rockfall and landslide prediction using geological, environmental, and sensor data. The models can predict the probability of rockfall occurrences, severity levels, and provide actionable recommendations.

## Project Structure

```
ml_project/
│
├── data/                  # Data storage
│   ├── raw/               # Raw input data
│   └── processed/         # Processed data ready for modeling
│
├── models/                # Trained and serialized models
│
├── notebooks/             # Jupyter notebooks for exploration and demonstration
│
├── scripts/               # Source code
│   ├── data_processing/   # Data loading and preprocessing utilities
│   ├── feature_engineering/ # Feature transformation and selection
│   └── model/             # Model training, evaluation, and serving code
│
└── tests/                 # Test files
```

## Models

This project implements three machine learning models for rockfall prediction:

1. **XGBoost**: Gradient boosting algorithm optimized for performance
2. **Random Forest**: Ensemble learning method using decision trees
3. **SVM (Support Vector Machine)**: For classification and regression analysis

## Installation

```bash
# Clone the repository
git clone https://github.com/your-repo/rockfall_prediction.git
cd rockfall_prediction

# Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install the package in development mode
pip install -e .
```

## Usage

### Data Preparation

```python
from scripts.data_processing.loader import load_dataset
from scripts.feature_engineering.engineer import engineer_features

# Load raw data
data = load_dataset("path/to/data.csv")

# Apply feature engineering
processed_data = engineer_features(data)
```

### Model Training

```python
from scripts.model.training import train_model

# Train an XGBoost model
model = train_model(processed_data, model_type="xgboost")
```

### Making Predictions

```python
from scripts.model.predict import predict_rockfall

# Make a prediction with new data
prediction = predict_rockfall(model, new_data)
print(prediction)
```

## License

[MIT](LICENSE)