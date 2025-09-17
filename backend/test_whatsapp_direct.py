"""
Direct WhatsApp messaging test (without status callbacks)
"""
import asyncio
import os
import sys
import logging
from twilio.rest import Client
from dotenv import load_dotenv

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Load environment variables directly
load_dotenv()

async def send_whatsapp_direct():
    """Send WhatsApp messages directly without callbacks"""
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
        
        # List of phone numbers to test
        test_numbers = [
            "+919959186924",
            "+918639133088"
        ]
        
        # Test message
        test_message = "This is a TEST WhatsApp message from the Rockfall Prediction System. No action required."
        
        logger.info(f"Sending test WhatsApp messages to {len(test_numbers)} numbers...")
        
        success_count = 0
        
        for phone in test_numbers:
            try:
                # Format WhatsApp numbers
                to_whatsapp = f"whatsapp:{phone}"
                from_whatsapp = f"whatsapp:{whatsapp_number}"
                
                # Personalized message
                personalized_message = f"{test_message}\n\nSent to: {phone}"
                
                logger.info(f"Sending to {phone}...")
                
                # Send message without status callback
                message = client.messages.create(
                    body=personalized_message,
                    from_=from_whatsapp,
                    to=to_whatsapp
                )
                
                logger.info(f"✅ Message sent to {phone}, SID: {message.sid}")
                success_count += 1
                
            except Exception as e:
                logger.error(f"❌ Failed to send to {phone}: {str(e)}")
            
            # Add delay between messages
            await asyncio.sleep(1)
            
        logger.info(f"Test complete. {success_count}/{len(test_numbers)} messages sent successfully.")
        
    except Exception as e:
        logger.error(f"Error in WhatsApp test: {str(e)}")

if __name__ == "__main__":
    asyncio.run(send_whatsapp_direct())