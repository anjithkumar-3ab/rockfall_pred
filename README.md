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
- **Responsive Interface**: Mobile-friendly design suitable for field use.

## Technology Stack

- **Frontend Framework**: React 19 with TypeScript
- **Build Tool**: Vite 7
- **Styling**: Tailwind CSS 4
- **Routing**: React Router 7
- **Data Visualization**: Chart.js with React-Chartjs-2
- **API Communication**: Axios
- **Date Handling**: date-fns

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

2. Install dependencies:
   ```bash
   npm install
   # or
   yarn
   ```

3. Start the development server:
   ```bash
   npm run dev
   # or
   yarn dev
   ```

4. Open your browser and navigate to `http://localhost:5173`

### Environment Variables

Create a `.env` file in the root directory with the following variables:

```
VITE_API_BASE_URL=http://your-api-url.com/api
```

For local development without a backend, the application will use mock data.

## Building for Production

```bash
npm run build
# or
yarn build
```

The build artifacts will be stored in the `dist/` directory.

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

## Future Enhancements

- User authentication and permission control
- Offline mode for field use
- Integration with GIS data
- Real-time sensor data integration
- Mobile application development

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
