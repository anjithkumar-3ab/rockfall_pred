"""
Check WhatsApp message delivery status
"""

import asyncio
import os
import sys
import logging
import argparse
from twilio.rest import Client

# Add the parent directory to the path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

async def check_message_status(message_sid=None):
    """Check the status of WhatsApp messages"""
    try:
        # Initialize Twilio client
        if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
            logger.error("Twilio credentials not configured. Check your environment variables.")
            return
        
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        
        if message_sid:
            # Check specific message
            logger.info(f"Checking status of message {message_sid}")
            
            try:
                message = client.messages(message_sid).fetch()
                print(f"Message {message_sid}:")
                print(f"  Status: {message.status}")
                print(f"  To: {message.to}")
                print(f"  From: {message.from_}")
                print(f"  Sent: {message.date_sent}")
                print(f"  Error Code: {message.error_code}")
                print(f"  Error Message: {message.error_message}")
            except Exception as e:
                logger.error(f"Error fetching message {message_sid}: {str(e)}")
        else:
            # List recent messages
            logger.info("Fetching recent messages...")
            
            messages = client.messages.list(limit=20)
            
            print(f"\nFound {len(messages)} recent messages:")
            for msg in messages:
                # Format date for readability
                date_str = msg.date_sent.strftime("%Y-%m-%d %H:%M:%S") if msg.date_sent else "Unknown"
                
                # Check if it's a WhatsApp message
                is_whatsapp = "whatsapp:" in msg.from_ or "whatsapp:" in msg.to
                msg_type = "WhatsApp" if is_whatsapp else "SMS"
                
                # Format recipient for readability
                to_clean = msg.to.replace("whatsapp:", "") if is_whatsapp else msg.to
                
                # Status emoji
                status_emoji = "✅" if msg.status in ["delivered", "read"] else "⏳" if msg.status in ["queued", "sending", "sent"] else "❌"
                
                print(f"{status_emoji} [{msg_type}] To: {to_clean} | Status: {msg.status} | Date: {date_str} | SID: {msg.sid}")
                
                # If there's an error, show details
                if msg.error_code:
                    print(f"   Error {msg.error_code}: {msg.error_message}")
            
            print("\nTo check a specific message, run: python check_whatsapp_status.py --message-sid YOUR_MESSAGE_SID")
            
    except Exception as e:
        logger.error(f"Error checking messages: {str(e)}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Check WhatsApp message delivery status")
    parser.add_argument("--message-sid", type=str, help="Check status of a specific message by SID")
    args = parser.parse_args()
    
    asyncio.run(check_message_status(args.message_sid))