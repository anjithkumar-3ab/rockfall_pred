# Alert System Documentation

The Rockfall Prediction System includes a robust multi-channel alert system for notifying personnel about potential rockfall risks. This document outlines the alert system's components, configuration, and usage.

## Features

- **Multi-channel Communication**: Send alerts via SMS, WhatsApp, and Voice calls based on risk level
- **Risk-based Escalation**: Different communication methods triggered by risk level severity
- **Geofencing**: Target alerts to contacts within specific geographic regions
- **Acknowledgment Tracking**: Monitor which alerts have been acknowledged by recipients
- **Auto-retry and Escalation**: Automatically retry unacknowledged alerts and escalate if needed
- **Daily Health Checks**: Automated daily system status reports
- **Analytics Dashboard**: Visualize alert statistics, delivery rates, and response times

## Architecture

The alert system consists of several components:

1. **Twilio Service**: Handles communication via SMS, WhatsApp, and Voice calls
2. **Redis Service**: Stores alert data and tracks acknowledgments
3. **Alert Service**: Core service for sending alerts based on risk level and location
4. **Alert Monitoring Service**: Background task that monitors unacknowledged alerts
5. **Scheduled Task Service**: Runs periodic tasks like daily health checks
6. **API Endpoints**: Handle incoming acknowledgments and provide analytics
7. **Frontend Components**: Visualize alert data and statistics

## Configuration

### Environment Variables

Add the following environment variables to your `.env` file:

```
# Twilio Configuration
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
TWILIO_WHATSAPP_NUMBER=+1234567890
TWILIO_VALIDATE_REQUESTS=True

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Alert Configuration
ALERT_ACK_TIMEOUT_MINUTES=5
ALERT_ESCALATION_LEVELS=["low", "medium", "high", "emergency"]
ALERT_DASHBOARD_URL=http://localhost:5173/alerts
BITLY_ACCESS_TOKEN=  # Optional for URL shortening

# Contact Configuration (JSON format)
ALERT_CONTACTS={"low":[{"name":"Site Manager","phone":"+1234567890"}],"medium":[{"name":"Site Manager","phone":"+1234567890"},{"name":"Safety Officer","phone":"+0987654321"}],"high":[{"name":"Site Manager","phone":"+1234567890"},{"name":"Safety Officer","phone":"+0987654321"},{"name":"Regional Manager","phone":"+1122334455"}],"emergency":[{"name":"Site Manager","phone":"+1234567890"},{"name":"Safety Officer","phone":"+0987654321"},{"name":"Regional Manager","phone":"+1122334455"},{"name":"Emergency Services","phone":"+911"}]}
```

### Contact Configuration

The `ALERT_CONTACTS` environment variable should contain a JSON object with contact information for each risk level. Contacts can also include geofence areas to target alerts to specific regions.

Example with geofencing:

```json
{
  "low": [
    {
      "name": "Site Manager",
      "phone": "+1234567890"
    }
  ],
  "medium": [
    {
      "name": "Site Manager",
      "phone": "+1234567890"
    },
    {
      "name": "Safety Officer",
      "phone": "+0987654321",
      "geofence": [
        {
          "name": "North Quarry",
          "points": [
            {"lat": 37.7749, "lon": -122.4194},
            {"lat": 37.7750, "lon": -122.4130},
            {"lat": 37.7800, "lon": -122.4130},
            {"lat": 37.7800, "lon": -122.4194}
          ]
        }
      ]
    }
  ]
}
```

## Using the Alert System

### Sending Alerts

Alerts can be sent from any part of the application by importing and using the alert service:

```python
from app.services.alert_service import alert_service

# Send an alert
result = alert_service.send_alert(
    risk_level="high",  # low, medium, high, emergency
    location={"lat": 37.7749, "lon": -122.4194},  # location coordinates
    message="Potential rockfall detected on north face with 75% probability",
    context={
        "sensor_data": {
            "rainfall_mm": 45.2,
            "vibration_acceleration": 0.35,
            "tilt_angle": 3.2
        }
    }
)
```

### Risk Levels and Escalation

The alert system uses four risk levels:

1. **Low**: SMS notifications only
2. **Medium**: SMS + WhatsApp messages
3. **High**: SMS + WhatsApp messages
4. **Emergency**: SMS + WhatsApp + Voice calls

### Alert Acknowledgment

Recipients can acknowledge alerts by replying to SMS messages with "ACK". If an alert is not acknowledged within the configured timeout period (default: 5 minutes), the system will:

1. Retry the alert at the same risk level
2. After another timeout period, escalate to the next risk level
3. If still unacknowledged, escalate to emergency level

### Analytics Dashboard

The alert analytics dashboard provides insights into:

- Total alerts sent
- Alerts by risk level and status
- Average acknowledgment time
- Delivery rates
- Trends over time

Access the dashboard at `/alerts` in the frontend application.

## API Endpoints

The alert system provides the following API endpoints:

- `POST /api/v1/alert/ack`: Handle SMS acknowledgments from Twilio
- `POST /api/v1/alert/status/{channel}`: Handle status callbacks from Twilio
- `GET /api/v1/alert/analytics`: Get alert statistics and analytics data

## Daily Health Checks

The system sends daily health check messages with the following information:

- Risk level summary for the previous day
- Maximum sensor readings
- Average sensor readings
- System operational status

Health checks are sent automatically at 9:00 AM each day.