import os
import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session

from app.models import get_db, Task
from app.schemas import TaskResponse
from config import settings

router = APIRouter()


@router.post("/upload", response_model=TaskResponse)
async def upload_video(
    file: UploadFile = File(...),
    mode: str = "full",
    target_lang: str = "vi",
    db: Session = Depends(get_db),
):
    # Validate extension
    ext = Path(file.filename).suffix.lower()
    if ext not in settings.allowed_extensions:
        raise HTTPException(status_code=400, detail=f"Unsupported file format: {ext}")

    # Read file
    content = await file.read()
    if len(content) > settings.max_file_size:
        raise HTTPException(status_code=400, detail="File too large (max 2GB)")

    # Save file
    task_id = str(uuid.uuid4())
    upload_dir = settings.storage_root / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_path = upload_dir / f"{task_id}{ext}"
    with open(file_path, "wb") as f:
        f.write(content)

    import json
    # Create task with mode stored in settings
    task = Task(
        id=task_id,
        name=file.filename,
        source_filename=file.filename,
        source_path=str(file_path),
        settings=json.dumps({"mode": mode, "target_lang": target_lang}),
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    # Start processing pipeline
    from worker.tasks.pipeline import run_pipeline
    run_pipeline(task_id, mode=mode)

    return task
