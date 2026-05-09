import json
from datetime import datetime
from pathlib import Path

from celery import chain

from worker.celery_app import celery_app
from app.models.database import SessionLocal
from app.models.task import Task
from app.utils import ffmpeg
from app.services.transcription import transcribe
from config import settings


def update_task(task_id: str, **kwargs):
    """Update task in DB and broadcast via Redis pub/sub."""
    db = SessionLocal()
    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if task:
            for k, v in kwargs.items():
                setattr(task, k, v)
            db.commit()

            # Broadcast progress via Redis for WebSocket relay
            try:
                import redis
                r = redis.from_url(settings.celery_broker_url)
                r.publish(f"task:{task_id}", json.dumps({
                    "task_id": task_id,
                    "status": task.status,
                    "current_step": task.current_step,
                    "progress": task.progress,
                }))
                r.close()
            except Exception:
                pass  # Non-critical: polling fallback
    finally:
        db.close()


def get_task(task_id: str) -> Task | None:
    db = SessionLocal()
    try:
        return db.query(Task).filter(Task.id == task_id).first()
    finally:
        db.close()


@celery_app.task(bind=True, name="pipeline.extract_audio")
def extract_audio(self, task_id: str) -> dict:
    """Step 1: Extract audio from video."""
    update_task(task_id, status="processing", current_step="extract_audio", progress=10)
    try:
        task = get_task(task_id)
        storage = Path(settings.storage_root) / task_id
        storage.mkdir(parents=True, exist_ok=True)

        audio_path = storage / "audio.wav"
        ffmpeg.extract_audio(task.source_path, audio_path)
        duration = ffmpeg.get_duration(task.source_path)

        update_task(task_id, audio_path=str(audio_path), duration=duration, progress=20)
        return {"task_id": task_id}
    except Exception as e:
        update_task(task_id, status="failed", error_message=str(e))
        raise


@celery_app.task(bind=True, name="pipeline.transcribe_audio")
def transcribe_audio(self, prev_result: dict) -> dict:
    """Step 2: Transcribe audio with faster-whisper."""
    task_id = prev_result["task_id"]
    update_task(task_id, current_step="transcribe", progress=30)
    try:
        task = get_task(task_id)
        segments = transcribe(task.audio_path)
        update_task(task_id, transcription=json.dumps(segments, ensure_ascii=False), progress=45)
        return {"task_id": task_id}
    except Exception as e:
        update_task(task_id, status="failed", error_message=str(e))
        raise


@celery_app.task(bind=True, name="pipeline.detect_and_remove_silence")
def detect_and_remove_silence(self, prev_result: dict) -> dict:
    """Step 3: Detect silence and remove from audio."""
    task_id = prev_result["task_id"]
    update_task(task_id, current_step="remove_silence", progress=50)
    try:
        task = get_task(task_id)
        storage = Path(task.audio_path).parent

        silence = ffmpeg.detect_silence(task.audio_path)
        if silence:
            clean_path = storage / "audio_clean.wav"
            ffmpeg.remove_silence(task.audio_path, clean_path, silence)
            update_task(task_id, audio_path=str(clean_path))

        update_task(task_id, progress=55)
        return {"task_id": task_id}
    except Exception as e:
        update_task(task_id, status="failed", error_message=str(e))
        raise


@celery_app.task(bind=True, name="pipeline.segment_audio")
def segment_audio(self, prev_result: dict) -> dict:
    """Step 4: Cut audio into segments based on transcription timestamps."""
    task_id = prev_result["task_id"]
    update_task(task_id, current_step="segment", progress=60)
    try:
        task = get_task(task_id)
        transcription = json.loads(task.transcription)
        storage = Path(task.audio_path).parent
        seg_dir = storage / "segments"
        seg_dir.mkdir(exist_ok=True)

        segments = []
        for i, seg in enumerate(transcription):
            seg_path = seg_dir / f"seg_{i:04d}.wav"
            ffmpeg.cut_segment(task.audio_path, seg_path, seg["start"], seg["end"])
            segments.append({
                "id": i,
                "start": seg["start"],
                "end": seg["end"],
                "text_zh": seg["text"],
                "text_vi": "",
                "audio_path": str(seg_path),
            })

        update_task(task_id, segments=json.dumps(segments, ensure_ascii=False), progress=65)
        return {"task_id": task_id}
    except Exception as e:
        update_task(task_id, status="failed", error_message=str(e))
        raise


@celery_app.task(bind=True, name="pipeline.translate_segments")
def translate_segments(self, prev_result: dict) -> dict:
    """Step 5: Translate Chinese segments to target language."""
    task_id = prev_result["task_id"]
    update_task(task_id, current_step="translate", progress=70)
    try:
        task = get_task(task_id)
        segments = json.loads(task.segments)

        # Read target language from task settings
        target_lang = "vi"
        if task.settings:
            try:
                target_lang = json.loads(task.settings).get("target_lang", "vi")
            except Exception:
                pass

        from app.services.translation import translate_batch
        zh_texts = [s["text_zh"] for s in segments]
        translated = translate_batch(zh_texts, source_lang="zh", target_lang=target_lang)

        for seg, txt in zip(segments, translated):
            if target_lang == "en":
                seg["text_en"] = txt
            else:
                seg["text_vi"] = txt

        update_task(task_id, segments=json.dumps(segments, ensure_ascii=False), progress=78)
        return {"task_id": task_id}
    except Exception as e:
        update_task(task_id, status="failed", error_message=str(e))
        raise


@celery_app.task(bind=True, name="pipeline.generate_subtitle")
def generate_subtitle(self, prev_result: dict) -> dict:
    """Step 6: Generate ASS dual-language subtitle."""
    task_id = prev_result["task_id"]
    update_task(task_id, current_step="generate_subtitle", progress=80)
    try:
        task = get_task(task_id)
        segments = json.loads(task.segments)
        storage = Path(task.audio_path).parent

        from app.services.subtitle import generate_ass
        ass_path = storage / "subtitle.ass"
        generate_ass(segments, ass_path)

        update_task(task_id, subtitle_path=str(ass_path), progress=85)
        return {"task_id": task_id}
    except Exception as e:
        update_task(task_id, status="failed", error_message=str(e))
        raise


@celery_app.task(bind=True, name="pipeline.clone_voice")
def clone_voice(self, prev_result: dict) -> dict:
    """Step 7: Clone voice and generate Vietnamese audio for each segment."""
    task_id = prev_result["task_id"]
    update_task(task_id, current_step="clone_voice", progress=87)
    try:
        task = get_task(task_id)

        if not settings.active_voice_id and not settings.reference_audio_path:
            update_task(task_id, progress=93)
            return {"task_id": task_id}

        segments = json.loads(task.segments)
        storage = Path(task.audio_path).parent
        voice_dir = storage / "voice"
        voice_dir.mkdir(exist_ok=True)

        from app.services.voice import synthesize_segments
        voice_segments = synthesize_segments(segments, voice_dir, task_id)

        voice_list_path = storage / "voice_list.txt"
        with open(voice_list_path, "w") as f:
            for vs in voice_segments:
                f.write(f"file '{vs['voice_path']}'\n")

        merged_voice = storage / "voice_merged.wav"
        import subprocess
        subprocess.run(
            ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(voice_list_path),
             "-c", "copy", str(merged_voice)],
            capture_output=True, check=True,
        )

        update_task(task_id, voice_clone_path=str(merged_voice), progress=93)
        return {"task_id": task_id}
    except Exception as e:
        update_task(task_id, status="failed", error_message=str(e))
        raise


@celery_app.task(bind=True, name="pipeline.compose_video")
def compose_video(self, prev_result: dict) -> dict:
    """Step 8: Compose final video with dubbed audio and subtitles."""
    task_id = prev_result["task_id"]
    update_task(task_id, current_step="compose", progress=95)
    try:
        task = get_task(task_id)
        storage = Path(task.audio_path).parent.parent
        output_path = storage / "output.mp4"

        if task.voice_clone_path:
            ffmpeg.compose_final(
                video_path=task.source_path,
                dubbed_audio_path=task.voice_clone_path,
                subtitle_path=task.subtitle_path,
                output_path=output_path,
            )
        else:
            ffmpeg.burn_subtitle(
                video_path=task.source_path,
                subtitle_path=task.subtitle_path,
                output_path=output_path,
            )

        update_task(
            task_id,
            status="completed",
            current_step=None,
            progress=100,
            output_path=str(output_path),
            completed_at=datetime.utcnow(),
        )
        return {"task_id": task_id, "output_path": str(output_path)}
    except Exception as e:
        update_task(task_id, status="failed", error_message=str(e))
        raise


@celery_app.task(bind=True, name="pipeline.compose_dub")
def compose_dub(self, prev_result: dict) -> dict:
    """Step 8b: Compose video with dubbed audio only, no subtitle burn."""
    task_id = prev_result["task_id"]
    update_task(task_id, current_step="compose", progress=95)
    try:
        task = get_task(task_id)
        storage = Path(task.audio_path).parent.parent
        output_path = storage / "output.mp4"

        ffmpeg.compose_dub(
            video_path=task.source_path,
            dubbed_audio_path=task.voice_clone_path,
            output_path=output_path,
        )

        update_task(
            task_id,
            status="completed",
            current_step=None,
            progress=100,
            output_path=str(output_path),
            completed_at=datetime.utcnow(),
        )
        return {"task_id": task_id, "output_path": str(output_path)}
    except Exception as e:
        update_task(task_id, status="failed", error_message=str(e))
        raise


def run_pipeline(task_id: str, mode: str = "full"):
    """Dispatch pipeline based on mode: full, edit, or dub."""
    if mode == "edit":
        chain(
            extract_audio.s(task_id),
            transcribe_audio.s(),
            detect_and_remove_silence.s(),
            segment_audio.s(),
            translate_segments.s(),
            generate_subtitle.s(),
            compose_video.s(),
        ).apply_async()
    elif mode == "dub":
        chain(
            extract_audio.s(task_id),
            transcribe_audio.s(),
            translate_segments.s(),
            clone_voice.s(),
            compose_dub.s(),
        ).apply_async()
    else:
        chain(
            extract_audio.s(task_id),
            transcribe_audio.s(),
            detect_and_remove_silence.s(),
            segment_audio.s(),
            translate_segments.s(),
            generate_subtitle.s(),
            clone_voice.s(),
            compose_video.s(),
        ).apply_async()
