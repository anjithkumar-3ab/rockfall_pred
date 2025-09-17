"""
Test WhatsApp messaging for specific contacts
"""
import asyncio
import os
import sys
import logging

# Add the parent directory to the path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.twilio_service import twilio_service

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

async def test_whatsapp_messaging():
    """Test sending WhatsApp messages to specific numbers"""
    try:
        # List of phone numbers to test
        test_numbers = [
            "+919959186924",
            "+918639133088"
        ]
        
        # Test message
        test_message = "This is a TEST WhatsApp message from the Rockfall Prediction System. No action required."
        
        logger.info(f"Sending test WhatsApp messages to {len(test_numbers)} numbers...")
        
        results = []
        
        for phone in test_numbers:
            # Format the message with recipient info for clarity
            personalized_message = f"{test_message}\n\nSent to: {phone}"
            
            # Send WhatsApp message
            result = twilio_service.send_whatsapp(
                to=phone,
                message=personalized_message
            )
            
            results.append({
                "phone": phone,
                "result": result
            })
            
            logger.info(f"WhatsApp to {phone}: {result.get('status')}")
            
            # Add a short delay between messages to avoid rate limiting
            await asyncio.sleep(1)
        
        # Summary
        success_count = sum(1 for r in results if r.get('result', {}).get('status') == 'sent')
        logger.info(f"Test complete. {success_count}/{len(test_numbers)} messages sent successfully.")
        
        # Detail view
        for result in results:
            status = result.get('result', {}).get('status', 'unknown')
            message_id = result.get('result', {}).get('message_id', 'N/A')
            error = result.get('result', {}).get('error', 'none')
            
            if status == 'sent':
                logger.info(f"✅ {result.get('phone')}: Message ID {message_id}")
            else:
                logger.error(f"❌ {result.get('phone')}: Failed - {error}")
                
    except Exception as e:
        logger.error(f"Error testing WhatsApp messaging: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_whatsapp_messaging())