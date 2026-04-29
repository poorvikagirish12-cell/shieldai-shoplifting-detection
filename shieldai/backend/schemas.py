from pydantic import BaseModel, field_validator
from enum import Enum
import re, datetime
from typing import Optional

class AlertLevel(str, Enum):
    all = "all"
    critical = "critical"
    none = "none"

# --- Contact Schemas ---
class ContactCreate(BaseModel):
    name: str
    phone_number: str
    role: str = "Security Staff"
    alert_level: AlertLevel = AlertLevel.all

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, v):
        cleaned = re.sub(r"[\s\-\(\)]", "", v)
        if not re.match(r"^\+?[1-9]\d{7,14}$", cleaned):
            raise ValueError("Invalid phone number. Use E.164 format e.g. +919876543210")
        return cleaned

    @field_validator("name")
    @classmethod
    def validate_name(cls, v):
        if len(v.strip()) < 2:
            raise ValueError("Name must be at least 2 characters")
        return v.strip()

class ContactUpdate(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    alert_level: Optional[AlertLevel] = None
    active: Optional[bool] = None

class ContactOut(BaseModel):
    id: int
    name: str
    phone_number: str
    role: str
    alert_level: AlertLevel
    active: bool
    created_at: datetime.datetime
    last_alerted: Optional[datetime.datetime] = None
    total_alerts: int
    model_config = {"from_attributes": True}

# --- Incident Schemas ---
class IncidentOut(BaseModel):
    id: int
    camera_id: str
    behavior: str
    confidence: float
    snapshot: Optional[str] = None
    sms_sent_to: Optional[str] = None
    resolved: bool
    timestamp: datetime.datetime
    model_config = {"from_attributes": True}

# --- Camera Schemas ---
class CameraCreate(BaseModel):
    camera_id: str
    name: str
    rtsp_url: str
    location: str = ""

class CameraOut(BaseModel):
    id: int
    camera_id: str
    name: str
    rtsp_url: str
    location: str
    active: bool
    created_at: datetime.datetime
    model_config = {"from_attributes": True}
