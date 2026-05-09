"""Download and convert Helsinki-NLP/opus-mt-zh-vi model to ctranslate2 format.

Usage:
    python scripts/download_translation_model.py
"""
import subprocess
import sys
from pathlib import Path

MODEL_ID = "Helsinki-NLP/opus-mt-zh-vi"
MODEL_DIR = Path(__file__).parent.parent / "models" / "opus-mt-zh-vi-ct2"


def main():
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    if (MODEL_DIR / "model.bin").exists():
        print(f"Model already exists at {MODEL_DIR}")
        return

    print(f"Downloading and converting {MODEL_ID}...")
    print(f"Target directory: {MODEL_DIR}")

    subprocess.check_call([
        sys.executable, "-m", "ctranslate2.converters.transformers",
        "--model_name_or_path", MODEL_ID,
        "--output_dir", str(MODEL_DIR),
        "--quantization", "int8",
        "--force",
    ])

    from transformers import AutoTokenizer
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    tokenizer.save_pretrained(str(MODEL_DIR))

    print(f"\nDone! Model saved to {MODEL_DIR}")


if __name__ == "__main__":
    main()
