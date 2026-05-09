import os

# Use HF mirror for users in China (huggingface.co is blocked)
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

from celery import Celery

from config import settings

celery_app = Celery(
    "video_processor",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    worker_concurrency=1,  # Single worker for GPU tasks
    worker_prefetch_multiplier=1,
)

# Import tasks to ensure they're registered with the Celery worker
from worker.tasks import pipeline  # noqa: F401
