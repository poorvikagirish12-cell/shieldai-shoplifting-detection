from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio

from database import engine
from models import Base
from routes import contacts, incidents, cameras

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ShieldAI Detection API", version="2.1")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(contacts.router)
app.include_router(incidents.router)
app.include_router(cameras.router)

active_connections: list[WebSocket] = []

async def broadcast(data: dict):
    for ws in active_connections:
        try:
            await ws.send_json(data)
        except Exception:
            pass

@app.websocket("/ws/alerts")
async def alerts_socket(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(websocket)

class CameraConfig(BaseModel):
    camera_id: str
    rtsp_url: str

@app.post("/cameras/start")
async def start_camera(config: CameraConfig):
    from inference import ShopDetector
    detector = ShopDetector()
    asyncio.create_task(detector.process_stream(config.rtsp_url, config.camera_id, broadcast))
    return {"status": "stream started", "camera_id": config.camera_id}

@app.get("/health")
def health():
    return {"status": "ok", "version": "2.1"}
