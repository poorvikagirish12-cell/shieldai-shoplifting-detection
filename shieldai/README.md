# ShieldAI — AI-Powered Shoplifting Detection System

A full-stack retail loss prevention platform using YOLOv8 pose estimation, 
ByteTrack person tracking, behavioral rule analysis, and Twilio SMS alerts.

## Project Structure

```
shieldai/
├── backend/
│   ├── main.py              # FastAPI app + WebSocket server
│   ├── database.py          # SQLAlchemy engine + session
│   ├── models.py            # DB models: Contact, Incident, Camera
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── detector.py          # Twilio SMS logic + contact filtering
│   ├── behavior_engine.py   # Keypoint-based gesture analysis
│   ├── inference.py         # Real-time RTSP stream processing
│   ├── train.py             # YOLOv8 model training script
│   ├── requirements.txt
│   ├── routes/
│   │   ├── contacts.py      # CRUD + test-SMS endpoints
│   │   ├── incidents.py     # Incident log + resolve endpoints
│   │   └── cameras.py       # Camera registration endpoints
│   └── tools/
│       └── annotate_helper.py  # Frame extraction + pre-labeling
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx    # Live monitor + alert feed
│   │   │   ├── IncidentLog.jsx  # Searchable incident table
│   │   │   └── Contacts.jsx     # Contact management UI
│   │   └── hooks/
│   │       ├── useAlertStream.js  # WebSocket hook
│   │       ├── useContacts.js     # Contacts API hook
│   │       └── useIncidents.js    # Incidents API hook
│   └── package.json
├── shoplifting_dataset/
│   ├── dataset.yaml         # YOLOv8 training config
│   ├── images/{train,val,test}/
│   └── labels/{train,val,test}/
└── .env.example
```

## Quick Start

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
cp ../.env.example .env   # fill in your Twilio credentials
python -c "from database import engine; from models import Base; Base.metadata.create_all(engine)"
uvicorn main:app --reload --port 8000
# API docs: http://localhost:8000/docs
```

### 2. Frontend

```bash
cd frontend
npm install
npm start
# Dashboard: http://localhost:3000
```

### 3. Train the detection model

```bash
cd backend
# Step 1: Extract and pre-label frames from your store footage
python tools/annotate_helper.py --video your_footage.mp4 --out ../shoplifting_dataset/raw --rate 3

# Step 2: Manually review labels in Roboflow / LabelStudio
#         Export as YOLOv8 format into shoplifting_dataset/

# Step 3: Train
python train.py

# Step 4: Evaluate
python train.py eval
```

### 4. Add a camera

```bash
curl -X POST http://localhost:8000/cameras/start \
  -H "Content-Type: application/json" \
  -d '{"camera_id": "CAM-01", "rtsp_url": "rtsp://192.168.1.100:554/stream"}'
```

## Behavioral Gestures Detected

| Gesture       | Logic                                          | Min Confidence |
|---------------|------------------------------------------------|----------------|
| Concealment   | Wrists below hip, converge toward torso        | 85%            |
| Rapid sweep   | Wrist travels >120px horizontally in <10 frames| 85%            |
| Bag stuffing  | Wrist oscillates ≥5 times at hip level         | 85%            |
| Label removal | (Requires custom-trained model)                | 85%            |

## SMS Alert Logic

- Contacts with `alert_level = all` receive SMS for any detection ≥ 85%
- Contacts with `alert_level = critical` receive SMS only for detections ≥ 95%
- Contacts with `alert_level = none` receive no SMS
- Per-camera cooldown: 60 seconds between alerts to prevent spam

## Training Data Targets

| Class        | Min Samples | Source                        |
|--------------|-------------|-------------------------------|
| concealment  | 800+        | CCTV + UCF-Crime dataset      |
| rapid_sweep  | 500+        | Staged in-store recordings    |
| bag_stuffing | 600+        | UCF-Crime + staged            |
| normal       | 3000+       | Any retail footage (negatives)|
