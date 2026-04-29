from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from models import Incident
from schemas import IncidentOut
from typing import List, Optional

router = APIRouter(prefix="/incidents", tags=["Incidents"])

@router.get("/", response_model=List[IncidentOut])
def list_incidents(
    camera_id: Optional[str] = None,
    resolved: Optional[bool] = None,
    limit: int = Query(default=50, le=200),
    db: Session = Depends(get_db)
):
    q = db.query(Incident)
    if camera_id:
        q = q.filter(Incident.camera_id == camera_id)
    if resolved is not None:
        q = q.filter(Incident.resolved == resolved)
    return q.order_by(Incident.timestamp.desc()).limit(limit).all()

@router.patch("/{incident_id}/resolve")
def resolve_incident(incident_id: int, db: Session = Depends(get_db)):
    incident = db.query(Incident).filter(Incident.id == incident_id).first()
    if not incident:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Incident not found")
    incident.resolved = True
    db.commit()
    return {"status": "resolved"}

@router.get("/stats")
def incident_stats(db: Session = Depends(get_db)):
    total = db.query(Incident).count()
    unresolved = db.query(Incident).filter(Incident.resolved == False).count()
    sms_sent = db.query(Incident).filter(Incident.sms_sent_to != None).count()
    return {"total": total, "unresolved": unresolved, "sms_sent": sms_sent}
