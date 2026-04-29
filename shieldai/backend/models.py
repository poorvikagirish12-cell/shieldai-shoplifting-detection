from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Enum, Text
from database import Base
import datetime, enum

class AlertLevel(str, enum.Enum):
    all = "all"
    critical = "critical"
    none = "none"

class Contact(Base):
    __tablename__ = "contacts"
    id           = Column(Integer, primary_key=True, index=True)
    name         = Column(String(100), nullable=False)
    phone_number = Column(String(20), unique=True, nullable=False)
    role         = Column(String(50), default="Security Staff")
    alert_level  = Column(Enum(AlertLevel), default=AlertLevel.all)
    active       = Column(Boolean, default=True)
    created_at   = Column(DateTime, default=datetime.datetime.utcnow)
    last_alerted = Column(DateTime, nullable=True)
    total_alerts = Column(Integer, default=0)

class Incident(Base):
    __tablename__ = "incidents"
    id           = Column(Integer, primary_key=True, index=True)
    camera_id    = Column(String(50), nullable=False)
    behavior     = Column(String(50), nullable=False)
    confidence   = Column(Float, nullable=False)
    snapshot     = Column(String(255), nullable=True)
    bbox         = Column(Text, nullable=True)  # JSON string
    sms_sent_to  = Column(Text, nullable=True)  # comma-separated numbers
    resolved     = Column(Boolean, default=False)
    timestamp    = Column(DateTime, default=datetime.datetime.utcnow)

class Camera(Base):
    __tablename__ = "cameras"
    id           = Column(Integer, primary_key=True, index=True)
    camera_id    = Column(String(50), unique=True, nullable=False)
    name         = Column(String(100), nullable=False)
    rtsp_url     = Column(String(255), nullable=False)
    location     = Column(String(100), default="")
    active       = Column(Boolean, default=True)
    created_at   = Column(DateTime, default=datetime.datetime.utcnow)
