import json

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.models import get_db, Task

router = APIRouter()


class SubtitleUpdate(BaseModel):
    content: str


class SegmentUpdate(BaseModel):
    text_zh: str
    text_vi: str


@router.get("/tasks/{task_id}/subtitle")
def get_subtitle(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not task.subtitle_path:
        raise HTTPException(status_code=404, detail="Subtitle not generated yet")

    with open(task.subtitle_path, "r", encoding="utf-8") as f:
        content = f.read()
    return {"content": content}


@router.put("/tasks/{task_id}/subtitle")
def update_subtitle(task_id: str, body: SubtitleUpdate, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not task.subtitle_path:
        raise HTTPException(status_code=404, detail="Subtitle not generated yet")

    with open(task.subtitle_path, "w", encoding="utf-8") as f:
        f.write(body.content)
    return {"message": "Subtitle updated"}


@router.get("/tasks/{task_id}/segments")
def get_segments(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not task.segments:
        raise HTTPException(status_code=404, detail="Segments not generated yet")

    segments = json.loads(task.segments)
    translations = json.loads(task.translation) if task.translation else []

    # Merge segments with translations
    translation_map = {t["id"]: t for t in translations}
    result = []
    for seg in segments:
        trans = translation_map.get(seg["id"], {})
        result.append({
            **seg,
            "text_vi": trans.get("text_vi", ""),
        })

    return {"segments": result}


@router.put("/tasks/{task_id}/segments/{seg_id}")
def update_segment(task_id: str, seg_id: int, body: SegmentUpdate, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    if not task.translation:
        raise HTTPException(status_code=404, detail="Translation not generated yet")

    translations = json.loads(task.translation)
    for t in translations:
        if t["id"] == seg_id:
            t["text_zh"] = body.text_zh
            t["text_vi"] = body.text_vi
            break
    else:
        raise HTTPException(status_code=404, detail="Segment not found")

    task.translation = json.dumps(translations, ensure_ascii=False)
    db.commit()
    return {"message": "Segment updated"}
