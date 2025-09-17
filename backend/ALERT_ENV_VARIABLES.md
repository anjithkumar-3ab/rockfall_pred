# Alert System Environment Variables

This document lists all environment variables required for the alert system configuration.

## Required Environment Variables

Add these to your `.env` file:

```
# Twilio Configuration (Required for sending alerts)
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
TWILIO_WHATSAPP_NUMBER=+1234567890
TWILIO_VALIDATE_REQUESTS=True

# Redis Configuration (Required for alert tracking)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0

# Alert Configuration
ALERT_ACK_TIMEOUT_MINUTES=5
ALERT_ESCALATION_LEVELS=["low", "medium", "high", "emergency"]
ALERT_DASHBOARD_URL=http://localhost:5173/alerts

# URL Shortening (Optional)
BITLY_ACCESS_TOKEN=

# Contact Configuration (JSON format - customize with your contacts)
ALERT_CONTACTS={"low":[{"name":"Site Manager","phone":"+1234567890"},{"name":"Site Contact 1","phone":"+919959186924"}],"medium":[{"name":"Site Manager","phone":"+1234567890"},{"name":"Safety Officer","phone":"+0987654321"},{"name":"Site Contact 1","phone":"+919959186924"},{"name":"Site Contact 2","phone":"+918639133088"}],"high":[{"name":"Site Manager","phone":"+1234567890"},{"name":"Safety Officer","phone":"+0987654321"},{"name":"Regional Manager","phone":"+1122334455"},{"name":"Site Contact 1","phone":"+919959186924"},{"name":"Site Contact 2","phone":"+918639133088"}],"emergency":[{"name":"Site Manager","phone":"+1234567890"},{"name":"Safety Officer","phone":"+0987654321"},{"name":"Regional Manager","phone":"+1122334455"},{"name":"Emergency Services","phone":"+911"},{"name":"Site Contact 1","phone":"+919959186924"},{"name":"Site Contact 2","phone":"+918639133088"}]}
```

## Notes

1. All Twilio variables are required to send alerts.
2. Phone numbers must be in E.164 format (e.g., +1234567890).
3. The WhatsApp number must be activated in your Twilio account.
4. Redis is required for tracking alert acknowledgments and status.
5. ALERT_CONTACTS must be valid JSON with contacts for each risk level.