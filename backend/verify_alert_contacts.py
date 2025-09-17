"""
Verify alert contacts configuration
"""

import os
import sys
import json
import logging
from pprint import pprint

# Add the parent directory to the path so we can import app modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.config import settings

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def verify_contacts():
    """Verify the alert contacts configuration"""
    try:
        # Get contacts from settings
        contacts = settings.ALERT_CONTACTS
        
        logger.info(f"Alert contacts loaded successfully. Found {sum(len(v) for v in contacts.values())} contacts in {len(contacts)} risk levels.")
        
        # Print out contacts by risk level
        for risk_level, level_contacts in contacts.items():
            print(f"\n=== {risk_level.upper()} RISK LEVEL: {len(level_contacts)} contacts ===")
            
            for i, contact in enumerate(level_contacts, 1):
                print(f"{i}. {contact.get('name')} - {contact.get('phone')}")
                
                # Check for WhatsApp support
                if risk_level in ["medium", "high", "emergency"]:
                    print(f"   [✓] Will receive WhatsApp messages")
                else:
                    print(f"   [ ] Will NOT receive WhatsApp messages")
                    
                # Check for voice calls
                if risk_level == "emergency":
                    print(f"   [✓] Will receive voice calls")
                else:
                    print(f"   [ ] Will NOT receive voice calls")
                
                # Check geofencing
                if contact.get('geofence'):
                    print(f"   [✓] Has {len(contact.get('geofence'))} geofence areas defined")
                else:
                    print(f"   [ ] No geofence restrictions")
        
        # Look for specific numbers
        target_numbers = ["+919959186924", "+918639133088"]
        print("\n=== VERIFYING SPECIFIC NUMBERS ===")
        
        for number in target_numbers:
            found_in = []
            
            for risk_level, level_contacts in contacts.items():
                for contact in level_contacts:
                    if contact.get('phone') == number:
                        found_in.append(risk_level)
            
            if found_in:
                print(f"{number}: Found in risk levels: {', '.join(found_in)}")
            else:
                print(f"{number}: NOT FOUND in any risk level")
                
        print("\n=== TWILIO CONFIGURATION ===")
        print(f"Twilio Account SID: {'Configured' if settings.TWILIO_ACCOUNT_SID else 'NOT CONFIGURED'}")
        print(f"Twilio Auth Token: {'Configured' if settings.TWILIO_AUTH_TOKEN else 'NOT CONFIGURED'}")
        print(f"Twilio Phone Number: {settings.TWILIO_PHONE_NUMBER if settings.TWILIO_PHONE_NUMBER else 'NOT CONFIGURED'}")
        print(f"Twilio WhatsApp Number: {settings.TWILIO_WHATSAPP_NUMBER if settings.TWILIO_WHATSAPP_NUMBER else 'NOT CONFIGURED'}")
        
    except Exception as e:
        logger.error(f"Error verifying contacts: {str(e)}")

if __name__ == "__main__":
    verify_contacts()