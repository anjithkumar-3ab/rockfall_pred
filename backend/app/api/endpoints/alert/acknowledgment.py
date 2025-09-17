"""
Alert acknowledgment API endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, Form, Request
from fastapi.responses import JSONResponse, PlainTextResponse
import logging
from typing import Dict, Any, Optional
from twilio.request_validator import RequestValidator
from app.core.config import settings
from app.services.redis_service import redis_service
from app.schemas.alert import AlertAcknowledgment, AlertResponse

logger = logging.getLogger(__name__)
router = APIRouter()

def validate_twilio_request(request: Request) -> bool:
    """
    Validate that the request actually came from Twilio
    
    Args:
        request: FastAPI request object
        
    Returns:
        True if the request is valid, False otherwise
    """
    try:
        # Get request data
        signature = request.headers.get("X-Twilio-Signature", "")
        url = str(request.url)
        form_data = {}
        
        # Get form data from request
        if hasattr(request, "form"):
            for key, value in request.form.items():
                form_data[key] = value
        
        # Validate request
        validator = RequestValidator(settings.TWILIO_AUTH_TOKEN)
        return validator.validate(url, form_data, signature)
    except Exception as e:
        logger.error(f"Error validating Twilio request: {str(e)}")
        return False

@router.post("/ack", response_class=PlainTextResponse)
async def acknowledge_alert(
    request: Request,
    From: str = Form(...),  # Phone number that sent the message
    Body: str = Form(...)   # Message body
) -> str:
    """
    Handle incoming SMS replies to acknowledge alerts
    
    Args:
        request: FastAPI request object
        From: Phone number that sent the message (automatically extracted from Twilio SMS)
        Body: Message body (automatically extracted from Twilio SMS)
        
    Returns:
        Plain text response with acknowledgment message
    """
    try:
        # Validate request came from Twilio
        if settings.TWILIO_VALIDATE_REQUESTS and not validate_twilio_request(request):
            logger.warning(f"Invalid Twilio request received from {From}")
            return "Error: Invalid request"
            
        # Process message body
        body = Body.strip().upper()
        phone = From.strip()
        
        # Check if the message is an acknowledgment
        if "ACK" in body:
            # Find relevant alert for this phone number
            # In real world, we'd need to extract an alert ID from the message or lookup by phone
            # For now, we'll just get the most recent alert for this phone number
            # This is a simplification that works because alerts are rare and recipients are few
            
            # Get unacknowledged alerts (only recent ones, e.g. last 12 hours)
            unack_alerts = redis_service.get_unacknowledged_alerts(older_than_minutes=12*60)
            
            # Filter for this phone number by searching contacts
            matched_alert = None
            for alert in unack_alerts:
                alert_id = alert.get("alert_id")
                contacts = redis_service.get_alert_contacts(alert_id)
                
                # Check if this phone number is in the contacts
                if any(contact.get("phone") == phone for contact in contacts):
                    matched_alert = alert
                    break
                    
            if matched_alert:
                alert_id = matched_alert.get("alert_id")
                
                # Acknowledge the alert
                success = redis_service.acknowledge_alert(
                    alert_id=alert_id,
                    contact_phone=phone,
                    message=body
                )
                
                if success:
                    logger.info(f"Alert {alert_id} acknowledged by {phone}")
                    return "Thank you for acknowledging the alert. Your response has been recorded."
                else:
                    logger.error(f"Failed to acknowledge alert for phone {phone}")
                    return "Sorry, we couldn't process your acknowledgment. Please try again or contact support."
            else:
                logger.warning(f"No matching active alert found for phone {phone}")
                return "No active alerts found for your number. If you received an alert message, it may have already been acknowledged or expired."
        else:
            logger.info(f"Received non-acknowledgment message from {phone}: {body}")
            return "To acknowledge an alert, please reply with 'ACK'"
    except Exception as e:
        logger.error(f"Error processing acknowledgment: {str(e)}")
        return "Sorry, an error occurred while processing your message. Please try again or contact support."

@router.post("/status/{channel}", response_model=AlertResponse)
async def alert_status_callback(
    request: Request,
    channel: str,
    MessageSid: Optional[str] = Form(None),
    MessageStatus: Optional[str] = Form(None),
    CallSid: Optional[str] = Form(None),
    CallStatus: Optional[str] = Form(None)
) -> Dict[str, Any]:
    """
    Handle Twilio status callbacks for SMS, WhatsApp, and voice calls
    
    Args:
        request: FastAPI request object
        channel: Communication channel (sms, whatsapp, call)
        MessageSid: Message SID from Twilio
        MessageStatus: Message status from Twilio
        CallSid: Call SID from Twilio
        CallStatus: Call status from Twilio
        
    Returns:
        JSON response with status
    """
    try:
        # Validate request came from Twilio
        if settings.TWILIO_VALIDATE_REQUESTS and not validate_twilio_request(request):
            logger.warning("Invalid Twilio status callback request")
            return AlertResponse(success=False, message="Invalid request").dict()
            
        # Process status update based on channel
        if channel in ["sms", "whatsapp"]:
            if not MessageSid or not MessageStatus:
                return AlertResponse(success=False, message="Missing required parameters").dict()
                
            # Log status update
            logger.info(f"{channel.upper()} status update: {MessageSid} - {MessageStatus}")
            
            # TODO: Update alert status in database or Redis cache
            # This would involve mapping the MessageSid back to the alert_id
            # and then updating the status of that specific alert channel
            
            return AlertResponse(
                success=True, 
                message=f"{channel} status updated",
                data={
                    "sid": MessageSid,
                    "status": MessageStatus
                }
            ).dict()
        
        elif channel == "call":
            if not CallSid or not CallStatus:
                return AlertResponse(success=False, message="Missing required parameters").dict()
                
            # Log status update
            logger.info(f"Voice call status update: {CallSid} - {CallStatus}")
            
            # TODO: Update alert status in database or Redis cache
            
            return AlertResponse(
                success=True, 
                message="Call status updated",
                data={
                    "sid": CallSid,
                    "status": CallStatus
                }
            ).dict()
        else:
            return AlertResponse(success=False, message=f"Invalid channel: {channel}").dict()
    except Exception as e:
        logger.error(f"Error processing status callback: {str(e)}")
        return AlertResponse(success=False, message=f"Error: {str(e)}").dict()