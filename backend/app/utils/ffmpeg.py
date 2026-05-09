import subprocess
import json
from pathlib import Path
from typing import Optional


def get_metadata(file_path: str | Path) -> dict:
    """Get video/audio metadata using ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(file_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


def get_duration(file_path: str | Path) -> float:
    """Get duration in seconds."""
    meta = get_metadata(file_path)
    return float(meta["format"]["duration"])


def extract_audio(
    video_path: str | Path,
    output_path: str | Path,
    sample_rate: int = 16000,
) -> Path:
    """Extract audio from video as mono WAV (for Whisper)."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", str(sample_rate),
        "-ac", "1",
        str(output_path),
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return Path(output_path)


def detect_silence(
    audio_path: str | Path,
    noise_db: str = "-30dB",
    min_duration: float = 0.5,
) -> list[dict]:
    """Detect silent segments using silencedetect filter."""
    cmd = [
        "ffmpeg",
        "-i", str(audio_path),
        "-af", f"silencedetect=noise={noise_db}:d={min_duration}",
        "-f", "null",
        "-",
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    segments = []
    start = None
    for line in result.stderr.split("\n"):
        if "silence_start:" in line:
            start = float(line.split("silence_start:")[1].strip().split()[0])
        elif "silence_end:" in line and start is not None:
            parts = line.split("silence_end:")[1].strip().split()
            end = float(parts[0])
            segments.append({"start": start, "end": end})
            start = None

    return segments


def remove_silence(
    audio_path: str | Path,
    output_path: str | Path,
    silence_segments: list[dict],
) -> Path:
    """Remove silent segments from audio, keeping only non-silent parts."""
    if not silence_segments:
        cmd = ["ffmpeg", "-y", "-i", str(audio_path), "-c", "copy", str(output_path)]
        subprocess.run(cmd, capture_output=True, check=True)
        return Path(output_path)

    duration = get_duration(audio_path)

    keep_segments = []
    prev_end = 0.0
    for seg in silence_segments:
        if seg["start"] > prev_end:
            keep_segments.append({"start": prev_end, "end": seg["start"]})
        prev_end = seg["end"]
    if prev_end < duration:
        keep_segments.append({"start": prev_end, "end": duration})

    if not keep_segments:
        raise ValueError("Entire audio is silent")

    filters = []
    for i, seg in enumerate(keep_segments):
        filters.append(
            f"[0:a]atrim=start={seg['start']}:end={seg['end']},asetpts=PTS-STARTPTS[a{i}]"
        )

    concat_inputs = "".join(f"[a{i}]" for i in range(len(keep_segments)))
    filters.append(f"{concat_inputs}concat=n={len(keep_segments)}:v=0:a=1[out]")

    filter_str = ";".join(filters)

    cmd = [
        "ffmpeg", "-y",
        "-i", str(audio_path),
        "-filter_complex", filter_str,
        "-map", "[out]",
        str(output_path),
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return Path(output_path)


def cut_segment(
    audio_path: str | Path,
    output_path: str | Path,
    start: float,
    end: float,
) -> Path:
    """Cut a segment from audio."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(audio_path),
        "-ss", str(start),
        "-to", str(end),
        "-c", "copy",
        str(output_path),
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return Path(output_path)


def burn_subtitle(
    video_path: str | Path,
    subtitle_path: str | Path,
    output_path: str | Path,
) -> Path:
    """Burn ASS subtitle into video."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-vf", f"ass={Path(subtitle_path).name}",
        "-c:a", "copy",
        str(output_path),
    ]
    subprocess.run(cmd, capture_output=True, check=True,
                   cwd=str(Path(subtitle_path).parent))
    return Path(output_path)


def compose_final(
    video_path: str | Path,
    dubbed_audio_path: str | Path,
    subtitle_path: str | Path,
    output_path: str | Path,
) -> Path:
    """Compose final video: dubbed audio only + burned subtitles (no original audio)."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-i", str(dubbed_audio_path),
        "-filter_complex",
        f"[0:v]ass={Path(subtitle_path).name}[vout]",
        "-map", "[vout]",
        "-map", "1:a",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-shortest",
        str(output_path),
    ]
    subprocess.run(cmd, capture_output=True, check=True,
                   cwd=str(Path(subtitle_path).parent))
    return Path(output_path)


def compose_dub(
    video_path: str | Path,
    dubbed_audio_path: str | Path,
    output_path: str | Path,
) -> Path:
    """Replace video audio with dubbed audio only (no subtitles)."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-i", str(dubbed_audio_path),
        "-map", "0:v",
        "-map", "1:a",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-shortest",
        str(output_path),
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    return Path(output_path)
