# Technical Documentation: Rockfall Prediction Application

This document provides technical details about the architecture, components, and data flow of the Rockfall Prediction Application.

## Application Architecture

The Rockfall Prediction Application follows a component-based architecture using React with TypeScript, built on top of Vite for optimal development experience and build performance.

### High-level Architecture

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│                 │     │                 │     │                 │
│  UI Components  │◄────┤  State & Logic  │◄────┤   API Layer     │
│                 │     │                 │     │                 │
└─────────────────┘     └─────────────────┘     └─────────────────┘
        ▲                       ▲                       ▲
        │                       │                       │
        └───────────────────────┼───────────────────────┘
                                │
                       ┌─────────────────┐
                       │                 │
                       │  Type System    │
                       │                 │
                       └─────────────────┘
```

### Core Technologies

- **React 19**: For building the UI components
- **TypeScript**: For type safety and improved development experience
- **React Router 7**: For client-side routing
- **Axios**: For API communication
- **Chart.js**: For data visualization
- **Tailwind CSS 4**: For styling

## Component Structure

The application is organized into several key component categories:

### Layout Components
Located in `src/components/layout/`, these define the overall structure of the application:
- `MainLayout.tsx`: The main application layout with header, footer, and content area
- `DashboardLayout.tsx`: Dashboard-specific layouts with grid and card components
- `Header.tsx` & `Footer.tsx`: Global header and footer components
- `Sidebar.tsx`: Navigation sidebar component

### Form Components
Located in `src/components/forms/rockfall/`, these handle user input for predictions:
- `RockfallForm.tsx`: The main form container with multi-step navigation
- `RockfallFormContext.tsx`: Shared state management for the multi-step form
- `GeologicalParametersForm.tsx`: Form for geological parameters
- `EnvironmentalParametersForm.tsx`: Form for environmental parameters
- `HistoricalParametersForm.tsx`: Form for historical data
- `HumanFactorsForm.tsx`: Form for human factors
- `ReviewForm.tsx`: Summary review before submission

### Chart Components
Located in `src/components/charts/`, these visualize the prediction data:
- `RiskGauge.tsx`: Semi-circular gauge showing risk probability
- `HistoricalChart.tsx`: Line chart showing risk trends over time
- `WarningStatusBadge.tsx`: Visual indicator of warning status
- `SeverityIndicator.tsx`: Visual representation of severity levels
- `ParameterComparison.tsx`: Charts comparing different input parameters
- `RecommendationList.tsx`: Formatted list of safety recommendations

### UI Components
Located in `src/components/ui/`, these are the basic building blocks:
- `Button.tsx`: Reusable button component with different variants
- `Input.tsx`: Form input elements
- `Select.tsx`: Dropdown selection component
- `Checkbox.tsx`: Checkbox input component
- `RangeSlider.tsx`: Range slider for numeric inputs

### Pages
Located in `src/pages/`, these represent the main routes of the application:
- `HomePage.tsx`: Dashboard overview with latest prediction and history
- `InputPage.tsx`: Page containing the input form for new predictions
- `ResultsPage.tsx`: Detailed view of prediction results
- `HistoricalDataPage.tsx`: Extended historical data analysis
- `NotFoundPage.tsx`: 404 error page

## Data Flow

The application follows a unidirectional data flow pattern:

1. **User Input**: Captured through form components
2. **Data Processing**: Validated and formatted in form context
3. **API Communication**: Sent to backend via API services
4. **Response Handling**: Processed and stored in state
5. **UI Rendering**: Displayed through visual components

### State Management

The application uses React's built-in state management with hooks:
- `useState` for component-local state
- `useEffect` for side effects like API calls
- Context API (in `RockfallFormContext.tsx`) for shared state across form steps

## API Integration

### API Client
The `src/services/api/client.ts` file configures Axios for API communication:
- Sets base URL from environment variables
- Handles request/response interceptors
- Manages error handling

### Service Implementations
The application includes two service implementations:
- `rockfallService.ts`: The production service that communicates with a real backend
- `mockRockfallService.ts`: A mock implementation for development and testing

### Mock Implementation
The mock service simulates API responses using:
- `mockPrediction()`: Generates prediction results based on input parameters
- `generateMockHistoricalData()`: Creates synthetic historical data
- `generateMockMonitoringData()`: Simulates monitoring time series data

## Data Types

The application uses TypeScript interfaces to define its data model:

### Main Types
Located in `src/types/rockfall.ts`:
- `RockfallInputParams`: The input parameters for prediction
- `RockfallPrediction`: The prediction output format
- `MonitoringDataPoint`: Individual monitoring data points

### API Types
Located in `src/types/api.ts`:
- `ApiResponse<T>`: Generic API response wrapper
- `PredictionResponse`: Specific response for prediction requests
- `HistoricalDataResponse`: Response format for historical data

## Error Handling

The application implements robust error handling:
- API request errors are caught and formatted
- Form validation prevents invalid submissions
- UI gracefully handles loading states and errors

## Performance Considerations

Several techniques are used to optimize performance:
- Component memoization to prevent unnecessary re-renders
- Lazy loading for chart components
- Throttling for form input validation
- Pagination for historical data

## Development and Build Process

The project uses Vite for development and building:
- `npm run dev`: Starts the development server
- `npm run build`: Creates production build
- `npm run preview`: Previews the production build

## Testing Strategy

- Component tests for UI elements
- Unit tests for utility functions
- Integration tests for form submission flows
- Mock service for testing without backend dependencies

## Security Considerations

- Input validation to prevent XSS
- Environment variables for sensitive configuration
- No credentials are stored in client-side code

## Future Technical Enhancements

- Code splitting for larger bundle optimization
- Service worker for offline support
- WebSocket integration for real-time monitoring
- State management solution (Redux/MobX) if state complexity increases

## Known Technical Limitations

- Currently uses mock data for development
- Chart.js has performance limitations with large datasets
- No integrated authentication system