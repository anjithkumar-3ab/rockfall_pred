# React + TypeScript + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Babel](https://babeljs.io/) for Fast Refresh
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:

# Rockfall Prediction Application

A modern web application for predicting and assessing rockfall risks using machine learning models with real-time visualization.

![Rockfall Prediction](https://via.placeholder.com/800x400?text=Rockfall+Prediction+Dashboard)

## Overview

This application provides a comprehensive interface for geological engineers, risk managers, and field personnel to predict and monitor rockfall risks. Using a sophisticated algorithm that considers geological features, environmental conditions, historical data, and human factors, it generates risk predictions with recommended safety actions.

## Key Features

- **Comprehensive Risk Prediction**: Input geological, environmental, historical, and human activity data to generate rockfall risk assessments.
- **Risk Visualization**: Interactive charts and gauges for clear risk communication.
- **Historical Analysis**: Track and analyze risk patterns over time.
- **Recommendations Engine**: Get actionable safety recommendations based on prediction results.
- **Real-Time Sensor Monitoring**: Live WebSocket-based visualization of sensor data.
- **3D Terrain Visualization**: Interactive 3D visualization of terrain data using deck.gl.
- **Advanced DEM Analytics**: Terrain analysis including slope, TWI, and Stream Power Index.
- **Multi-channel Alert System**: SMS, WhatsApp, and Voice alerts with acknowledgment tracking.
- **Responsive Interface**: Mobile-friendly design suitable for field use.

## Technology Stack

- **Frontend Framework**: React 19 with TypeScript
- **Build Tool**: Vite 7
- **Styling**: Tailwind CSS 4
- **Routing**: React Router 7
- **Data Visualization**: Chart.js with React-Chartjs-2
- **3D Visualization**: deck.gl with MapLibre GL
- **Real-Time Communication**: WebSockets
- **Time-Series Database**: InfluxDB
- **Alert System**: Twilio (SMS, WhatsApp, Voice) with Redis for tracking
- **API Communication**: Axios
- **Date Handling**: date-fns
- **Backend**: FastAPI (Python)
- **Terrain Analysis**: richdem, pyproj, rasterio

## Project Structure

```
src/
├── components/            # Reusable UI components
│   ├── charts/            # Data visualization components
│   ├── forms/             # Input forms for different parameter types
│   ├── layout/            # Layout components (header, footer, etc.)
│   └── ui/                # Basic UI elements (buttons, inputs, etc.)
├── pages/                 # Application pages/routes
├── services/              # API services and communication
│   └── api/               # API client and service implementations
├── types/                 # TypeScript interfaces and type definitions
└── utils/                 # Utility functions
    └── validators/        # Form validation utilities
```

## Parameter Categories

### Geological Parameters
- **Slope Angle**: The angle of the slope face (degrees)
- **Slope Height**: Vertical height of the slope (meters)
- **Rock Mass Rating**: Quality rating of the rock mass (0-100)
- **Discontinuity Spacing**: Average spacing between fractures (meters)
- **Discontinuity Orientation**: Angle of discontinuities relative to slope (degrees)
- **Rock Density**: Density of the rock material (kg/m³)

### Environmental Parameters
- **Rainfall Intensity**: Amount of rainfall (mm/day)
- **Seismic Activity**: Peak Ground Acceleration (g)
- **Temperature Variation**: Daily temperature change (degrees Celsius)
- **Weathering Degree**: Extent of rock weathering (scale 0-5)

### Historical Parameters
- **Previous Rockfalls**: Number of previous rockfall events
- **Time Since Last Event**: Days since the last recorded event

### Human Factors
- **Blasting Activity**: Indicates if blasting is conducted nearby
- **Excavation Nearby**: Indicates if excavation is happening nearby

## Prediction Outputs

- **Probability of Failure**: Likelihood of rockfall occurrence (0-100%)
- **Severity Level**: Categorized as low, moderate, high, or very high
- **Potential Volume**: Estimated rockfall volume (cubic meters)
- **Runout Distance**: Expected travel distance of falling rocks (meters)
- **Recommended Actions**: Safety measures to mitigate risk
- **Confidence Level**: Reliability of the prediction
- **Warning Status**: Overall status (safe, watch, warning, danger)

## Getting Started

### Prerequisites

- Node.js (v18.0 or higher)
- npm or yarn

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/rockfall-prediction.git
   cd rockfall-prediction
   ```

2. Install frontend dependencies:
   ```bash
   npm install
   # or
   yarn
   ```

3. Install backend dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   cd ..
   ```

4. Start the application using the provided script:
   ```bash
   # On Windows
   run_app.bat
   
   # On macOS/Linux
   chmod +x run_app.sh
   ./run_app.sh
   ```

5. Open your browser and navigate to `http://localhost:5173`

### Optional: Setting up InfluxDB

1. Install InfluxDB 2.x following the [official documentation](https://docs.influxdata.com/influxdb/v2/install/)

2. Create an organization, bucket, and API token

3. Update your `.env` files with the appropriate credentials

### Environment Variables

Create a `.env` file in the root directory with the following variables:

```
# API Configuration
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_USE_MOCK_API=true

# WebSocket Configuration
VITE_WS_URL=ws://localhost:8000/ws/sensor-data
```

For local development without a backend, set `VITE_USE_MOCK_API=true` to use mock data.

### Backend Environment Variables

Create a `.env` file in the `backend` directory with the following variables:

```
# InfluxDB Configuration
INFLUXDB_URL=http://localhost:8086
INFLUXDB_TOKEN=my-token
INFLUXDB_ORG=rockfall
INFLUXDB_BUCKET=sensor_data

# WebSocket Configuration
WEBSOCKET_UPDATE_INTERVAL=2.0

# Twilio Alert Configuration
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
TWILIO_WHATSAPP_NUMBER=+1234567890

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Alert Configuration
ALERT_ACK_TIMEOUT_MINUTES=5
ALERT_DASHBOARD_URL=http://localhost:5173/alerts
```

## Building for Production

```bash
npm run build
# or
yarn build
```

The build artifacts will be stored in the `dist/` directory.

## Alert System Documentation

For detailed information about the alert system, including configuration, usage, and features, please refer to the [Alert System Documentation](docs/ALERT_SYSTEM.md).

Additional alert system environment variables are documented in the [Alert Environment Variables](backend/ALERT_ENV_VARIABLES.md) file.

### Testing Alert System

To verify the alert system configuration and test sending alerts:

```bash
# Check alert contacts configuration
cd backend
python verify_alert_contacts.py

# Test sending WhatsApp messages to specific numbers
python test_whatsapp_messaging.py

# Test the complete alert system with SMS, WhatsApp, and voice calls
python test_alert_sending.py

# Check status of recent message deliveries
python check_whatsapp_status.py

# Check status of a specific message
python check_whatsapp_status.py --message-sid YOUR_MESSAGE_SID
```

## API Integration

The application is designed to communicate with a backend API that provides:

- Rockfall predictions based on input parameters
- Historical data for trend analysis
- Monitoring data for real-time assessment

For development purposes, a mock service is included that simulates these API responses.

## Development Guidelines

### Code Style

- Use TypeScript for all components and services
- Follow React functional component patterns with hooks
- Maintain proper typing for all functions and components
- Use async/await for asynchronous operations

### Adding New Features

1. Create necessary types in the `types/` directory
2. Implement API services in `services/api/`
3. Create UI components in the appropriate directories
4. Update pages to incorporate new components

## New Features Added

### Real-Time Sensor Monitoring
- Live WebSocket streaming of sensor data
- Multi-metric visualization with Chart.js
- Support for multiple sensor streams
- Customizable chart display

### 3D Terrain Visualization
- Interactive 3D terrain rendering using deck.gl
- Multiple terrain indices (elevation, slope, TWI, SPI)
- Heatmap overlays for risk visualization
- MapLibre GL integration for base maps

### Advanced DEM Analytics
- Terrain index computation (slope, TWI, SPI)
- DEM tile fetching and caching
- Custom terrain generation and analysis
- Configurable resolution and area size

### Sensor Data Storage
- InfluxDB integration for time-series data
- Real-time data ingestion API
- Historical sensor data queries
- WebSocket broadcasting

### Multi-Channel Alert System
- SMS, WhatsApp, and Voice call alerts using Twilio
- Risk-based escalation with different channels for different risk levels
- Alert acknowledgment tracking with Redis
- Geofenced alerts to target specific areas
- Auto-retry and escalation for unacknowledged alerts
- Daily health check summaries
- Alert analytics dashboard with delivery statistics

## Future Enhancements

- User authentication and permission control
- Offline mode for field use
- Advanced GIS data integration
- Machine learning on real-time sensor data
- Mobile application development
- LiDAR data integration

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Contact

For any questions or support, please contact:

- Project Lead: [your-email@example.com](mailto:your-email@example.com)
- Issue Tracker: [GitHub Issues](https://github.com/yourusername/rockfall-prediction/issues)

## Acknowledgements

- Chart.js for visualization components
- Tailwind CSS for styling
- The open-source community for their invaluable tools and libraries

You can also install [eslint-plugin-react-x](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-dom) for React-specific lint rules:

```js
// eslint.config.js
import reactX from 'eslint-plugin-react-x'
import reactDom from 'eslint-plugin-react-dom'

export default tseslint.config([
  globalIgnores(['dist']),
  {
    files: ['**/*.{ts,tsx}'],
    extends: [
      // Other configs...
      // Enable lint rules for React
      reactX.configs['recommended-typescript'],
      // Enable lint rules for React DOM
      reactDom.configs.recommended,
    ],
    languageOptions: {
      parserOptions: {
        project: ['./tsconfig.node.json', './tsconfig.app.json'],
        tsconfigRootDir: import.meta.dirname,
      },
      // other options...
    },
  },
])
```
