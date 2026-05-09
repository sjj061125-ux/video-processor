import os

# Use HF mirror for users in China (huggingface.co is blocked)
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import upload, task, subtitle, voice, settings as settings_api
from app.models.database import engine, Base
from app.ws.progress import websocket_endpoint

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Video Processor API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routes
app.include_router(upload.router, prefix="/api", tags=["upload"])
app.include_router(task.router, prefix="/api", tags=["task"])
app.include_router(subtitle.router, prefix="/api", tags=["subtitle"])
app.include_router(voice.router, prefix="/api", tags=["voice"])
app.include_router(settings_api.router, prefix="/api", tags=["settings"])

# WebSocket
app.add_api_websocket_route("/ws/tasks/{task_id}", websocket_endpoint)

# Static files
app.mount("/storage", StaticFiles(directory="storage"), name="storage")


@app.get("/")
async def root():
    return {"message": "Video Processor API"}
