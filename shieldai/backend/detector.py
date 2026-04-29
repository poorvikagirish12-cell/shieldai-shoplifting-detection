import os
import time
from twilio.rest import Client
from database import SessionLocal
from models import Contact, AlertLevel


def send_theft_alert(phone_number: str, camera_id: str, confidence: float) -> str:
    """Send SMS alert via Twilio. Returns message SID."""
    account_sid = os.environ["TWILIO_ACCOUNT_SID"]
    auth_token  = os.environ["TWILIO_AUTH_TOKEN"]
    from_number = os.environ["TWILIO_FROM_NUMBER"]

    client = Client(account_sid, auth_token)
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    body = (
        f"⚠️ SECURITY ALERT: Suspicious activity detected on {camera_id} "
        f"at {ts} (confidence: {confidence:.0%}). "
        f"View live feed: https://yourdashboard.com/live/{camera_id}"
    )
    msg = client.messages.create(body=body, from_=from_number, to=phone_number)
    return msg.sid


def get_active_contacts(confidence: float) -> list[str]:
    """Return phone numbers eligible to receive this alert based on their alert_level."""
    db = SessionLocal()
    try:
        contacts = db.query(Contact).filter(Contact.active == True).all()
        eligible = []
        for c in contacts:
            if c.alert_level == AlertLevel.none:
                continue
            if c.alert_level == AlertLevel.critical and confidence < 0.95:
                continue
            eligible.append(c.phone_number)
        return eligible
    finally:
        db.close()


def record_alert_sent(phone_number: str):
    """Update last_alerted timestamp and increment total_alerts counter."""
    import datetime
    db = SessionLocal()
    try:
        c = db.query(Contact).filter(Contact.phone_number == phone_number).first()
        if c:
            c.last_alerted = datetime.datetime.utcnow()
            c.total_alerts += 1
            db.commit()
    finally:
        db.close()
