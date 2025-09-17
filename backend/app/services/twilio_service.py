"""
Twilio service for sending alerts via SMS, WhatsApp, and voice calls
"""

import logging
from typing import Dict, Any, Optional, List
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException
from app.core.config import settings
import pyshorteners

logger = logging.getLogger(__name__)

class TwilioService:
    """Service for sending alerts via Twilio"""
    
    def __init__(self):
        """Initialize Twilio client"""
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.phone_number = settings.TWILIO_PHONE_NUMBER
        self.whatsapp_number = settings.TWILIO_WHATSAPP_NUMBER
        
        # Check if Twilio is configured
        if not self.account_sid or not self.auth_token or not self.phone_number:
            logger.warning("Twilio is not fully configured. Some features may not work.")
            self.client = None
        else:
            self.client = Client(self.account_sid, self.auth_token)
            logger.info("Twilio client initialized")
            
        # Initialize URL shortener
        self.shortener = pyshorteners.Shortener()
        if settings.BITLY_ACCESS_TOKEN:
            self.shortener = pyshorteners.Shortener(api_key=settings.BITLY_ACCESS_TOKEN)
        
    def shorten_url(self, url: str) -> str:
        """Shorten a URL using Bitly or TinyURL"""
        try:
            if settings.BITLY_ACCESS_TOKEN:
                return self.shortener.bitly.short(url)
            else:
                return self.shortener.tinyurl.short(url)
        except Exception as e:
            logger.error(f"Error shortening URL: {str(e)}")
            return url
            
    def format_message(self, risk_level: str, message: str, sensor_data: Dict[str, Any], dashboard_url: Optional[str] = None) -> str:
        """
        Format an alert message with risk level, context, and sensor data
        
        Args:
            risk_level: Risk level (low, medium, high, emergency)
            message: Alert message
            sensor_data: Dictionary of sensor readings
            dashboard_url: URL to dashboard (optional)
            
        Returns:
            Formatted message text
        """
        # Format risk level with appropriate emoji
        risk_emoji = {
            "low": "🟢",
            "medium": "🟡",
            "high": "🟠",
            "emergency": "🔴"
        }
        
        # Format message header
        formatted_message = f"{risk_emoji.get(risk_level.lower(), '❗')} ROCKFALL ALERT: {risk_level.upper()}\n\n"
        formatted_message += f"{message}\n\n"
        
        # Add key sensor readings
        if sensor_data:
            formatted_message += "Key readings:\n"
            for key, value in sensor_data.items():
                if isinstance(value, float):
                    formatted_message += f"• {key}: {value:.2f}\n"
                else:
                    formatted_message += f"• {key}: {value}\n"
            formatted_message += "\n"
            
        # Add dashboard link if available
        if dashboard_url:
            short_url = self.shorten_url(dashboard_url)
            formatted_message += f"View details: {short_url}\n\n"
            
        # Add reply instructions for acknowledgment
        formatted_message += "Reply 'ACK' to acknowledge this alert."
        
        return formatted_message
    
    def send_sms(self, to: str, message: str) -> Dict[str, Any]:
        """
        Send an SMS message using Twilio
        
        Args:
            to: Recipient phone number (including country code)
            message: Message content
            
        Returns:
            Dictionary with status and message ID
        """
        try:
            if not self.client:
                logger.error("Twilio client not initialized")
                return {"status": "failed", "error": "Twilio client not initialized"}
                
            # Send message
            sms = self.client.messages.create(
                body=message,
                from_=self.phone_number,
                to=to,
                status_callback=f"{settings.ALERT_DASHBOARD_URL}/api/v1/alert/status/sms"
            )
            
            logger.info(f"SMS sent to {to}, SID: {sms.sid}")
            return {"status": "sent", "message_id": sms.sid}
        except TwilioRestException as e:
            logger.error(f"Twilio error sending SMS: {str(e)}")
            return {"status": "failed", "error": str(e)}
        except Exception as e:
            logger.error(f"Error sending SMS: {str(e)}")
            return {"status": "failed", "error": str(e)}
            
    def send_whatsapp(self, to: str, message: str) -> Dict[str, Any]:
        """
        Send a WhatsApp message using Twilio
        
        Args:
            to: Recipient phone number (including country code)
            message: Message content
            
        Returns:
            Dictionary with status and message ID
        """
        try:
            if not self.client or not self.whatsapp_number:
                logger.error("Twilio WhatsApp not configured")
                return {"status": "failed", "error": "Twilio WhatsApp not configured"}
                
            # Format WhatsApp number
            to_whatsapp = f"whatsapp:{to}"
            from_whatsapp = f"whatsapp:{self.whatsapp_number}"
            
            # Send message
            whatsapp = self.client.messages.create(
                body=message,
                from_=from_whatsapp,
                to=to_whatsapp,
                status_callback=f"{settings.ALERT_DASHBOARD_URL}/api/v1/alert/status/whatsapp"
            )
            
            logger.info(f"WhatsApp sent to {to}, SID: {whatsapp.sid}")
            return {"status": "sent", "message_id": whatsapp.sid}
        except TwilioRestException as e:
            logger.error(f"Twilio error sending WhatsApp: {str(e)}")
            return {"status": "failed", "error": str(e)}
        except Exception as e:
            logger.error(f"Error sending WhatsApp: {str(e)}")
            return {"status": "failed", "error": str(e)}
            
    def make_voice_call(self, to: str, message: str) -> Dict[str, Any]:
        """
        Make a voice call using Twilio TwiML
        
        Args:
            to: Recipient phone number (including country code)
            message: Message to convert to speech
            
        Returns:
            Dictionary with status and call ID
        """
        try:
            if not self.client:
                logger.error("Twilio client not initialized")
                return {"status": "failed", "error": "Twilio client not initialized"}
                
            # Create a TwiML response with the message
            twiml = f"""
            <Response>
                <Say voice="alice" language="en-US">
                    Urgent Rockfall Alert. {message}
                    Please check your phone for details and acknowledge this alert.
                    This message will repeat once.
                </Say>
                <Pause length="1"/>
                <Say voice="alice" language="en-US">
                    I repeat. Urgent Rockfall Alert. {message}
                    Please check your phone for details and acknowledge this alert.
                </Say>
            </Response>
            """
            
            # Make the call
            call = self.client.calls.create(
                twiml=twiml,
                from_=self.phone_number,
                to=to,
                status_callback=f"{settings.ALERT_DASHBOARD_URL}/api/v1/alert/status/call"
            )
            
            logger.info(f"Voice call placed to {to}, SID: {call.sid}")
            return {"status": "calling", "call_id": call.sid}
        except TwilioRestException as e:
            logger.error(f"Twilio error making voice call: {str(e)}")
            return {"status": "failed", "error": str(e)}
        except Exception as e:
            logger.error(f"Error making voice call: {str(e)}")
            return {"status": "failed", "error": str(e)}

# Initialize Twilio service
twilio_service = TwilioService()