"""
Test script to verify alert sending to configured contacts
"""

import asyncio
import os
import sys
import logging

# Add the parent directory to the path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.alert_service import alert_service

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

async def test_alert_sending():
    """Send test alerts to verify configuration"""
    try:
        logger.info("Sending test alert to contacts...")

        # Test location (can be customized as needed)
        test_location = {"lat": 17.385, "lon": 78.486}  # Hyderabad coordinates
        
        # Test message
        test_message = "This is a TEST alert from the Rockfall Prediction System. Please acknowledge with 'ACK'."
        
        # Send a medium level alert to test both WhatsApp and SMS
        result = await alert_service.send_alert(
            risk_level="medium",
            location=test_location,
            message=test_message,
            context={
                "test": True,
                "sensor_data": {
                    "rainfall_mm": 25.5,
                    "vibration_acceleration": 0.15,
                    "tilt_angle": 2.1,
                    "temperature_C": 28.3
                }
            }
        )
        
        logger.info(f"Alert sending result: {result}")
        
        # Print out contact details for verification
        if result.get("success"):
            logger.info(f"Alert sent successfully to {len(result.get('contacts', []))} contacts:")
            for contact in result.get('contacts', []):
                logger.info(f"  - {contact}")
                
            # Print results for each delivery attempt
            for attempt in result.get('results', []):
                logger.info(f"Delivery to {attempt.get('contact')} ({attempt.get('phone')}):")
                for channel, result_data in attempt.get('results', {}).items():
                    logger.info(f"  - {channel}: {result_data.get('status')}")
        else:
            logger.error(f"Failed to send alert: {result.get('message')}")
            
    except Exception as e:
        logger.error(f"Error testing alert sending: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_alert_sending())