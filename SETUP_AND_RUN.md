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

## Quick Start (Both Frontend & Backend)

The easiest way to run the entire application is using the provided scripts:

```
# Windows
run_app.bat

# Linux/Mac
chmod +x run_app.sh
./run_app.sh
```

This will start both the frontend and backend servers in separate terminals.

## Running the Frontend Manually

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

## Running the Backend Manually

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

# WebSocket Configuration
VITE_WS_URL=ws://localhost:8000/ws/sensor-data
```

- `VITE_API_BASE_URL`: The URL of the backend API
- `VITE_USE_MOCK_API`: 
  - Set to `true` to use mock data (useful when developing without the backend)
  - Set to `false` to connect to the real backend API
- `VITE_WS_URL`: The WebSocket URL for real-time sensor data

### Backend Configuration (.env file)

The backend configuration should be stored in a `.env` file in the backend directory:

```
# InfluxDB Configuration
INFLUXDB_URL=http://localhost:8086
INFLUXDB_TOKEN=my-token
INFLUXDB_ORG=rockfall
INFLUXDB_BUCKET=sensor_data

# WebSocket Configuration
WEBSOCKET_UPDATE_INTERVAL=2.0
```

- `INFLUXDB_URL`: The URL of your InfluxDB instance
- `INFLUXDB_TOKEN`: Authentication token for InfluxDB
- `INFLUXDB_ORG`: Organization name in InfluxDB
- `INFLUXDB_BUCKET`: Bucket name for storing sensor data
- `WEBSOCKET_UPDATE_INTERVAL`: How often to broadcast sensor data in seconds

### Dependencies

#### New Frontend Dependencies

The following packages have been added for the new features:

- `deck.gl`: 3D visualization library
- `maplibre-gl`: Open-source maps rendering
- `react-map-gl`: React wrapper for MapLibre GL
- `react-use-websocket`: React hooks for WebSocket communication
- `@deck.gl/core`, `@deck.gl/layers`, `@deck.gl/react`: Additional deck.gl components
- `@types/deck.gl`, `@types/mapbox-gl`: TypeScript types for visualization libraries

#### New Backend Dependencies

The following Python packages have been added for the new features:

- `influxdb-client`: Client for InfluxDB time-series database
- `websockets`: WebSocket support for FastAPI
- `richdem`: Digital Elevation Model processing
- `owslib`: OGC Web Map Tile Service client
- `pyproj`: Cartographic projections
- `rasterio`: Geospatial raster data processing
- `python-dotenv`: Environment variable management

### Troubleshooting

If you encounter a "Network Error" when using the prediction feature:

1. Check if the backend server is running correctly at http://localhost:8000
2. Verify that the frontend can reach the backend by opening http://localhost:8000/api/v1/docs in your browser
3. If the backend is not accessible, you can:
   - Fix any backend issues if possible
   - Set `VITE_USE_MOCK_API=true` in the `.env` file to use mock data instead

For WebSocket connection issues:

1. Check if the WebSocket endpoint is accessible at `ws://localhost:8000/ws/sensor-data`
2. Verify that the WebSocket port isn't blocked by a firewall
3. Check the browser console for connection errors

For 3D terrain visualization issues:

1. Make sure WebGL is enabled in your browser
2. Update your graphics drivers if you experience rendering problems
3. Try a different browser if visualization is slow or unresponsive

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