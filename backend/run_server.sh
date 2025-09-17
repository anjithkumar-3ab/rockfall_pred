#!/bin/bash
echo "Installing requirements..."
pip install -r requirements.txt

echo "Creating placeholder models if needed..."
python create_placeholder_models.py

echo "Running model tests..."
python test_models.py

echo "Starting FastAPI server..."
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000