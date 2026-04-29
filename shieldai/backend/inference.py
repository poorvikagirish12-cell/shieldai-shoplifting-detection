import cv2
import asyncio
import time
import json
import os
import numpy as np
from ultralytics import YOLO
from behavior_engine import BehaviorEngine
from detector import send_theft_alert, get_active_contacts, record_alert_sent
from database import SessionLocal
from models import Incident

CONFIDENCE_THRESHOLD = 0.85
SMS_COOLDOWN = 60  # seconds per camera
SNAPSHOT_DIR = "snapshots"
os.makedirs(SNAPSHOT_DIR, exist_ok=True)


def save_snapshot(frame: np.ndarray, camera_id: str, incident_id: int) -> str:
    filename = f"{SNAPSHOT_DIR}/{camera_id}_{incident_id}_{int(time.time())}.jpg"
    cv2.imwrite(filename, frame)
    return filename


def log_incident(camera_id: str, behavior: str, confidence: float,
                 snapshot: str, bbox: list, phones_alerted: list[str]) -> int:
    db = SessionLocal()
    try:
        incident = Incident(
            camera_id=camera_id,
            behavior=behavior,
            confidence=confidence,
            snapshot=snapshot,
            bbox=json.dumps(bbox),
            sms_sent_to=",".join(phones_alerted) if phones_alerted else None,
        )
        db.add(incident)
        db.commit()
        db.refresh(incident)
        return incident.id
    finally:
        db.close()


class ShopDetector:
    def __init__(self, model_path: str = "runs/shieldai/shoplifting-v1/weights/best.pt"):
        try:
            self.model = YOLO(model_path)
            print(f"Loaded custom model: {model_path}")
        except Exception:
            self.model = YOLO("yolov8x-pose.pt")
            print("Loaded base pose model (custom model not found — train first)")
        self.engine = BehaviorEngine()
        self.last_alert: dict[str, float] = {}

    async def process_stream(self, rtsp_url: str, camera_id: str, ws_broadcast):
        cap = cv2.VideoCapture(rtsp_url)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        while True:
            ret, frame = cap.read()
            if not ret:
                await asyncio.sleep(0.1)
                continue

            results = self.model.track(frame, persist=True, tracker="bytetrack.yaml", verbose=False)[0]

            if results.keypoints is None:
                await asyncio.sleep(0)
                continue

            for i, (box, kpts) in enumerate(zip(results.boxes, results.keypoints.data)):
                track_id = int(box.id) if box.id is not None else i
                bbox     = box.xyxy[0].tolist()
                behavior = self.engine.analyze(
                    track_id=track_id,
                    keypoints=kpts.cpu().numpy(),
                    bbox=bbox
                )

                if behavior and behavior["confidence"] >= CONFIDENCE_THRESHOLD:
                    now = time.time()
                    phones_alerted = []

                    if now - self.last_alert.get(camera_id, 0) > SMS_COOLDOWN:
                        self.last_alert[camera_id] = now
                        contacts = get_active_contacts(behavior["confidence"])
                        for phone in contacts:
                            send_theft_alert(phone, camera_id, behavior["confidence"])
                            record_alert_sent(phone)
                            phones_alerted.append(phone)

                    # Save snapshot and log to DB
                    incident_id = log_incident(
                        camera_id=camera_id,
                        behavior=behavior["behavior"],
                        confidence=behavior["confidence"],
                        snapshot="",  # placeholder; update after save
                        bbox=bbox,
                        phones_alerted=phones_alerted
                    )
                    snapshot_path = save_snapshot(frame, camera_id, incident_id)

                    # Broadcast to dashboard
                    await ws_broadcast({
                        "type": "ALERT",
                        "camera_id": camera_id,
                        "incident_id": incident_id,
                        "timestamp": time.strftime("%H:%M:%S"),
                        "behavior": behavior["behavior"],
                        "confidence": behavior["confidence"],
                        "bbox": bbox,
                        "snapshot": snapshot_path,
                        "sms_sent": len(phones_alerted) > 0
                    })

            await asyncio.sleep(0)

        cap.release()
