# How to Run the Rockfall Prediction Project

This document provides instructions for running both the frontend and backend components of the Rockfall Prediction project.

## Prerequisites

- Node.js (v16 or higher)
- Python (v3.8 or higher)
- Git

## Project Structure

The project consists of two main components:
1. Frontend - React application built with Vite
2. Backend - Python FastAPI application with machine learning models

## Running the Frontend

The frontend is a React application using Vite for building and serving. Follow these steps to run it:

1. Navigate to the project root directory:
   ```
   cd rockfall_vite
   ```

2. Install the dependencies:
   ```
   npm install
   ```

3. Start the development server:
   ```
   npm run dev
   ```

   The frontend will be available at http://localhost:5173 (or another port if 5173 is in use)

## Running the Backend

The backend is a Python FastAPI application. Follow these steps to run it:

1. Navigate to the backend directory:
   ```
   cd rockfall_vite/backend
   ```

2. Create and activate a virtual environment (optional but recommended):
   ```
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # Linux/Mac
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

4. Start the backend server:
   ```
   # Windows
   run_server.bat
   
   # Linux/Mac
   ./run_server.sh
   ```

   The backend API will be available at http://localhost:8000/api/v1

## Configuration Options

### Frontend Configuration (.env file)

The frontend configuration is stored in the `.env` file in the project root:

```
# API Configuration
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_USE_MOCK_API=false
```

- `VITE_API_BASE_URL`: The URL of the backend API
- `VITE_USE_MOCK_API`: 
  - Set to `true` to use mock data (useful when developing without the backend)
  - Set to `false` to connect to the real backend API

### Troubleshooting

If you encounter a "Network Error" when using the prediction feature:

1. Check if the backend server is running correctly at http://localhost:8000
2. Verify that the frontend can reach the backend by opening http://localhost:8000/api/v1/docs in your browser
3. If the backend is not accessible, you can:
   - Fix any backend issues if possible
   - Set `VITE_USE_MOCK_API=true` in the `.env` file to use mock data instead

## Running in Production

To build the frontend for production:

```
npm run build
```

This will create a `dist` directory with optimized production files that can be served by a static web server.

The backend can be deployed using a production ASGI server like Uvicorn or Gunicorn behind a reverse proxy like Nginx.

## Running Tests

To run backend tests:

```
# Windows
cd backend
run_tests.bat

# Linux/Mac
cd backend
./run_tests.sh
```