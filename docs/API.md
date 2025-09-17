# API Documentation: Rockfall Prediction Application

This documentation provides comprehensive details about the API endpoints used by the Rockfall Prediction Application. It's intended for developers who need to implement or interact with the backend services.

## Base URL

All API endpoints are relative to the base URL:

```
https://api.example.com/api
```

For local development, the base URL is typically:

```
http://localhost:3000/api
```

## Authentication

Currently, the API does not require authentication. This will be implemented in future versions.

## Response Format

All API responses follow a standard format:

```json
{
  "success": true|false,
  "data": { ... },
  "error": "Error message if success is false",
  "timestamp": "2023-10-15T14:22:10.123Z"
}
```

- `success`: Indicates whether the request was successful
- `data`: Contains the response data (only present if success is true)
- `error`: Error message if the request failed (only present if success is false)
- `timestamp`: ISO timestamp of when the response was generated

## API Endpoints

### Prediction

#### Create Prediction

Submits parameters and generates a rockfall prediction.

- **URL**: `/predict`
- **Method**: `POST`
- **Content Type**: `application/json`

**Request Body**:

```json
{
  "slopeAngle": 65,
  "slopeHeight": 120,
  "rockMassRating": 60,
  "discontinuitySpacing": 0.8,
  "discontinuityOrientation": 45,
  "rockDensity": 2700,
  "rainfallIntensity": 35,
  "seismicActivity": 0.2,
  "temperatureVariation": 15,
  "weatheringDegree": 3,
  "previousRockfalls": 2,
  "timeSinceLastEvent": 45,
  "blastingActivity": true,
  "excavationNearby": false
}
```

**Response**:

```json
{
  "success": true,
  "data": {
    "probabilityOfFailure": 0.65,
    "severityLevel": "high",
    "potentialVolume": 230.5,
    "runoutDistance": 175.2,
    "recommendedActions": [
      "Implement evacuation procedures for high-risk areas",
      "Suspend blasting activities during periods of heavy rainfall",
      "Increase monitoring frequency in historically active areas"
    ],
    "confidenceLevel": 0.8,
    "warningStatus": "warning"
  },
  "timestamp": "2023-10-15T14:22:10.123Z"
}
```

#### Get Prediction by ID

Retrieves a specific prediction by its ID.

- **URL**: `/predictions/{id}`
- **Method**: `GET`
- **URL Parameters**: `id` - The ID of the prediction to retrieve

**Response**:

```json
{
  "success": true,
  "data": {
    "id": "pred-1234abc",
    "date": "2023-10-15T10:30:00.000Z",
    "inputParams": {
      "slopeAngle": 65,
      "slopeHeight": 120,
      "rockMassRating": 60,
      "discontinuitySpacing": 0.8,
      "discontinuityOrientation": 45,
      "rockDensity": 2700,
      "rainfallIntensity": 35,
      "seismicActivity": 0.2,
      "temperatureVariation": 15,
      "weatheringDegree": 3,
      "previousRockfalls": 2,
      "timeSinceLastEvent": 45,
      "blastingActivity": true,
      "excavationNearby": false
    },
    "prediction": {
      "probabilityOfFailure": 0.65,
      "severityLevel": "high",
      "potentialVolume": 230.5,
      "runoutDistance": 175.2,
      "recommendedActions": [
        "Implement evacuation procedures for high-risk areas",
        "Suspend blasting activities during periods of heavy rainfall",
        "Increase monitoring frequency in historically active areas"
      ],
      "confidenceLevel": 0.8,
      "warningStatus": "warning"
    }
  },
  "timestamp": "2023-10-15T14:22:10.123Z"
}
```

### Historical Data

#### Get Historical Predictions

Retrieves historical prediction data with pagination.

- **URL**: `/historical`
- **Method**: `GET`
- **Query Parameters**:
  - `limit` (optional): Number of records to return (default: 10)
  - `offset` (optional): Starting index for pagination (default: 0)

**Response**:

```json
{
  "success": true,
  "data": {
    "predictions": [
      {
        "id": "pred-1234abc",
        "date": "2023-10-15T10:30:00.000Z",
        "inputParams": { ... },
        "prediction": { ... }
      },
      {
        "id": "pred-5678def",
        "date": "2023-10-08T09:15:00.000Z",
        "inputParams": { ... },
        "prediction": { ... }
      }
    ],
    "total": 24,
    "limit": 10,
    "offset": 0
  },
  "timestamp": "2023-10-15T14:22:10.123Z"
}
```

### Monitoring Data

#### Get Monitoring Data

Retrieves monitoring data for a specific time period.

- **URL**: `/monitoring`
- **Method**: `GET`
- **Query Parameters**:
  - `startDate`: Start date in ISO format (required)
  - `endDate`: End date in ISO format (required)
  - `parameters` (optional): Comma-separated list of parameters to include

**Response**:

```json
{
  "success": true,
  "data": {
    "monitoringData": [
      {
        "timestamp": "2023-10-15T08:00:00.000Z",
        "parameter": "rainfallIntensity",
        "value": 25.4,
        "locationId": "MAIN-01"
      },
      {
        "timestamp": "2023-10-15T08:00:00.000Z",
        "parameter": "seismicActivity",
        "value": 0.15,
        "locationId": "MAIN-01"
      }
    ]
  },
  "timestamp": "2023-10-15T14:22:10.123Z"
}
```

## Error Codes

| Status Code | Description |
|-------------|-------------|
| 400 | Bad Request - Invalid parameters |
| 404 | Not Found - Resource not found |
| 500 | Internal Server Error |

## Error Responses

Example error response:

```json
{
  "success": false,
  "error": "Invalid input parameters: slopeAngle must be between 0 and 90",
  "timestamp": "2023-10-15T14:22:10.123Z"
}
```

## Parameter Validation

### Geological Parameters

| Parameter | Type | Required | Validation |
|-----------|------|----------|------------|
| slopeAngle | number | Yes | 0 - 90 degrees |
| slopeHeight | number | Yes | > 0 meters |
| rockMassRating | number | Yes | 0 - 100 |
| discontinuitySpacing | number | Yes | > 0 meters |
| discontinuityOrientation | number | Yes | 0 - 360 degrees |
| rockDensity | number | Yes | > 0 kg/m³ |

### Environmental Parameters

| Parameter | Type | Required | Validation |
|-----------|------|----------|------------|
| rainfallIntensity | number | Yes | ≥ 0 mm/day |
| seismicActivity | number | Yes | ≥ 0 g |
| temperatureVariation | number | Yes | ≥ 0 degrees Celsius |
| weatheringDegree | number | Yes | 0 - 5 |

### Historical Parameters

| Parameter | Type | Required | Validation |
|-----------|------|----------|------------|
| previousRockfalls | number | Yes | ≥ 0 |
| timeSinceLastEvent | number | Yes | ≥ 0 days |

### Human Factors

| Parameter | Type | Required | Validation |
|-----------|------|----------|------------|
| blastingActivity | boolean | Yes | true/false |
| excavationNearby | boolean | Yes | true/false |

## Implementing a Mock Server

For development purposes, you can implement a mock server using Express.js:

```javascript
const express = require('express');
const cors = require('cors');
const app = express();
const port = 3000;

app.use(cors());
app.use(express.json());

// Your mock implementation here, similar to mockRockfallService.ts

app.listen(port, () => {
  console.log(`Mock API server running at http://localhost:${port}`);
});
```

## Rate Limiting

The API currently does not implement rate limiting. This will be added in future versions.

## Versioning

API versioning is not currently implemented. When versioning is added, it will follow the pattern:

```
/api/v1/predict
```

## Future API Features

- Authentication and authorization
- Batch prediction requests
- Real-time data streaming via WebSockets
- Advanced filtering for historical data
- Custom prediction models