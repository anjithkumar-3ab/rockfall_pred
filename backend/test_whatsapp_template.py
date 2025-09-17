"""
Send template-based WhatsApp message using Twilio
"""
import os
import sys
import json
import logging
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

def send_template_message():
    """Send WhatsApp message using pre-approved template"""
    try:
        # Twilio credentials
        account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        whatsapp_number = os.getenv("TWILIO_WHATSAPP_NUMBER")
        
        if not account_sid or not auth_token or not whatsapp_number:
            logger.error("Twilio credentials not fully configured in .env file")
            return
            
        # Initialize Twilio client
        client = Client(account_sid, auth_token)
        
        # Template SID from your request
        content_sid = "HXb5b62575e6e4ff6129ad7c8efe1f983e"
        
        # Template variables
        variables = {
            "1": "12/1",
            "2": "3pm"
        }
        
        # List of phone numbers to test
        test_numbers = [
            "+919959186924",
            "+918639133088"
        ]
        
        logger.info(f"Sending template messages to {len(test_numbers)} numbers...")
        
        for phone in test_numbers:
            try:
                # Format WhatsApp numbers
                to_whatsapp = f"whatsapp:{phone}"
                from_whatsapp = f"whatsapp:{whatsapp_number}"
                
                logger.info(f"Sending template to {phone}...")
                
                # Send message with template
                message = client.messages.create(
                    content_sid=content_sid,
                    content_variables=json.dumps(variables),
                    from_=from_whatsapp,
                    to=to_whatsapp
                )
                
                logger.info(f"✅ Template sent to {phone}, SID: {message.sid}")
                
            except Exception as e:
                logger.error(f"❌ Failed to send template to {phone}: {str(e)}")
                
        logger.info("Test complete.")
        
    except Exception as e:
        logger.error(f"Error in template test: {str(e)}")

if __name__ == "__main__":
    send_template_message()