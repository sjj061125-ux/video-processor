from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.models import get_db, Task
from app.schemas import TaskResponse, TaskList

router = APIRouter()


@router.get("/tasks", response_model=TaskList)
def list_tasks(skip: int = 0, limit: int = 50, db: Session = Depends(get_db)):
    tasks = db.query(Task).order_by(Task.created_at.desc()).offset(skip).limit(limit).all()
    total = db.query(Task).count()
    return TaskList(tasks=tasks, total=total)


@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/tasks/{task_id}")
def delete_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Delete associated files
    import os
    for attr in ["source_path", "audio_path", "subtitle_path", "voice_clone_path", "output_path"]:
        path = getattr(task, attr)
        if path and os.path.exists(path):
            os.remove(path)

    db.delete(task)
    db.commit()
    return {"message": "Task deleted"}


@router.post("/tasks/{task_id}/retry", response_model=TaskResponse)
def retry_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status != "failed":
        raise HTTPException(status_code=400, detail="Only failed tasks can be retried")

    task.status = "pending"
    task.error_message = None
    task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(task)

    import json
    mode = "full"
    if task.settings:
        try:
            mode = json.loads(task.settings).get("mode", "full")
        except Exception:
            pass
    from worker.tasks.pipeline import run_pipeline
    run_pipeline(task_id, mode=mode)

    return task


@router.post("/tasks/{task_id}/cancel", response_model=TaskResponse)
def cancel_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status != "processing":
        raise HTTPException(status_code=400, detail="Only processing tasks can be cancelled")

    task.status = "failed"
    task.error_message = "Cancelled by user"
    task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(task)

    # TODO: revoke celery task
    return task


@router.post("/tasks/{task_id}/start", response_model=TaskResponse)
def start_task(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.status != "pending":
        raise HTTPException(status_code=400, detail="Only pending tasks can be started")

    import json
    mode = "full"
    if task.settings:
        try:
            mode = json.loads(task.settings).get("mode", "full")
        except Exception:
            pass
    from worker.tasks.pipeline import run_pipeline
    run_pipeline(task_id, mode=mode)

    return task


@router.get("/tasks/{task_id}/download/{file_type}")
def download_file(task_id: str, file_type: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    from fastapi.responses import FileResponse
    import os

    file_map = {
        "output": task.output_path,
        "subtitle": task.subtitle_path,
        "audio": task.audio_path,
    }

    file_path = file_map.get(file_type)
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"{file_type} not available")

    from pathlib import Path as P
    filename = f"{task.name}_{file_type}{P(file_path).suffix}"
    return FileResponse(file_path, filename=filename)
