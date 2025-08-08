from twilio.rest import Client
import os
from dotenv import load_dotenv

load_dotenv()

TWILIO_SID = os.getenv("TWILIO_SID")
TWILIO_TOKEN = os.getenv("TWILIO_TOKEN")
TWILIO_FROM = os.getenv("TWILIO_FROM")

try:
    client = Client(TWILIO_SID, TWILIO_TOKEN)
except Exception as e:
    print("Twilio client could not be initialized. Check .env. Error:", e)
    client = None

def send_whatsapp_message(to_number: str, message_body: str):
    if not client:
        print("Twilio client not available. Message not sent.")
        return
    if not to_number.startswith('+'):
        to_number = f"+91{to_number}"
    try:
        message = client.messages.create(
            from_=TWILIO_FROM,
            body=message_body,
            to=f"whatsapp:{to_number}"
        )
        print(f"Message sent to {to_number}. SID: {message.sid}")
    except Exception as e:
        print(f"Error sending WhatsApp message to {to_number}: {e}")
        raise