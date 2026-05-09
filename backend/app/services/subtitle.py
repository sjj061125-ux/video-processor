from pathlib import Path


def format_ass_time(seconds: float) -> str:
    """Convert seconds to ASS time format: H:MM:SS.CC"""
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    cs = int((seconds % 1) * 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def generate_ass(segments: list[dict], output_path: str | Path) -> Path:
    """Generate ASS subtitle file with Vietnamese on top (white, large)
    and Chinese on bottom (gray, smaller).

    Each segment: {"start": float, "end": float, "text_zh": str, "text_vi": str}
    """
    # Bottom center with 10% safety margin from bottom edge
    # Alignment 2 = bottom center, MarginV=108 (10% of 1080)
    header = """[Script Info]
Title: Video Subtitle
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Arial,24,&H0000FFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,20,20,216,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

    lines = []
    for seg in segments:
        start = format_ass_time(seg["start"])
        end = format_ass_time(seg["end"])

        translated = seg.get("text_en") or seg.get("text_vi") or ""
        if translated:
            text = f"{{\\fs30}}{translated}{{\\r}}\\N{{\\fs22}}{seg['text_zh']}{{\\r}}"
        else:
            text = f"{{\\fs22}}{seg['text_zh']}{{\\r}}"
        lines.append(
            f"Dialogue: 0,{start},{end},Sub,,0,0,0,,{text}"
        )

    content = header + "\n".join(lines) + "\n"

    path = Path(output_path)
    path.write_text(content, encoding="utf-8-sig")
    return path
