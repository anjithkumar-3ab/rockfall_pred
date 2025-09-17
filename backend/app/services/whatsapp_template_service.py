"""
Enhanced WhatsApp service with template support
"""

import asyncio
import os
import sys
import logging
import json
from twilio.rest import Client
from dotenv import load_dotenv

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

class WhatsAppTemplateService:
    """Service for sending WhatsApp messages using templates"""
    
    def __init__(self):
        """Initialize Twilio client"""
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.whatsapp_number = os.getenv("TWILIO_WHATSAPP_NUMBER")
        
        # Define template SIDs
        self.templates = {
            "alert": "HXb5b62575e6e4ff6129ad7c8efe1f983e"  # Your template SID
        }
        
        # Check if Twilio is configured
        if not self.account_sid or not self.auth_token or not self.whatsapp_number:
            logger.warning("Twilio is not fully configured. WhatsApp templates may not work.")
            self.client = None
        else:
            self.client = Client(self.account_sid, self.auth_token)
            logger.info("WhatsApp template service initialized")
    
    def send_alert_template(self, to, date_str, time_str, details=None):
        """
        Send a WhatsApp alert using the pre-approved template
        
        Args:
            to: Recipient phone number (including country code)
            date_str: Date string for template variable 1
            time_str: Time string for template variable 2
            details: Additional details (unused in current template)
            
        Returns:
            Dictionary with status and message ID
        """
        try:
            if not self.client or not self.whatsapp_number:
                logger.error("Twilio WhatsApp not configured")
                return {"status": "failed", "error": "Twilio WhatsApp not configured"}
                
            # Format WhatsApp numbers
            to_whatsapp = f"whatsapp:{to}"
            from_whatsapp = f"whatsapp:{self.whatsapp_number}"
            
            # Template variables
            variables = {
                "1": date_str,
                "2": time_str
            }
            
            logger.info(f"Sending alert template to {to}...")
            
            # Send message with template
            message = self.client.messages.create(
                content_sid=self.templates["alert"],
                content_variables=json.dumps(variables),
                from_=from_whatsapp,
                to=to_whatsapp
            )
            
            logger.info(f"WhatsApp template sent to {to}, SID: {message.sid}")
            return {"status": "sent", "message_id": message.sid}
            
        except Exception as e:
            logger.error(f"Error sending WhatsApp template: {str(e)}")
            return {"status": "failed", "error": str(e)}

# Initialize service
whatsapp_template_service = WhatsAppTemplateService()

# Test function
async def test_alert_to_contacts():
    """Test sending alerts to specified contacts"""
    contacts = [
        "+919959186924",
        "+918639133088"
    ]
    
    for phone in contacts:
        result = whatsapp_template_service.send_alert_template(
            to=phone,
            date_str="Today",
            time_str="Now"
        )
        
        if result.get("status") == "sent":
            logger.info(f"✅ Alert sent to {phone}")
        else:
            logger.error(f"❌ Failed to send alert to {phone}: {result.get('error')}")
        
        # Add delay between messages
        await asyncio.sleep(1)

if __name__ == "__main__":
    # If run directly, test the service
    asyncio.run(test_alert_to_contacts())