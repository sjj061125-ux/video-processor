"""Start Fish Speech 1.5 API server directly via subprocess."""
import subprocess, sys

python = r"C:\Users\Administrator\miniconda3\envs\cosyvoice\python.exe"
repo = r"c:\Users\Administrator\Desktop\zdjj\models\fish-speech"
ckpt = r"c:\Users\Administrator\Desktop\zdjj\models\fish-speech-1.5"

env = {**__import__("os").environ, "PYTHONPATH": repo}

cmd = [
    python,
    f"{repo}/tools/api_server.py",
    "--mode", "tts",
    "--llama-checkpoint-path", ckpt,
    "--decoder-checkpoint-path", f"{ckpt}/firefly-gan-vq-fsq-8x1024-21hz-generator.pth",
    "--decoder-config-name", "firefly_gan_vq",
    "--device", "cpu",
    "--listen", "0.0.0.0:8085",
    "--half",
]

subprocess.run(cmd, cwd=repo, env=env)
