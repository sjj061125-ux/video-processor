FROM nvidia/cuda:12.6.0-runtime-ubuntu24.04

RUN apt-get update && apt-get install -y \
    python3.10 python3.10-venv python3-pip \
    git git-lfs ffmpeg libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Clone Fish Speech
RUN git clone --depth 1 https://github.com/fishaudio/fish-speech.git /app/fish-speech

# Install PyTorch with CUDA 12.6 (Blackwell support)
RUN pip install --no-cache-dir \
    torch torchaudio --index-url https://download.pytorch.org/whl/cu126

# Install Fish Speech deps (skip openai-whisper since we don't use it)
RUN cd /app/fish-speech && \
    pip install --no-cache-dir \
    -r requirements.txt \
    -i https://mirrors.aliyun.com/pypi/simple/ \
    --trusted-host mirrors.aliyun.com || true && \
    pip install --no-cache-dir fastapi uvicorn soundfile numpy

# Copy app code
COPY main.py /app/main.py

# Create data directories
RUN mkdir -p /data/voices /data/checkpoints

EXPOSE 8085

ENV CHECKPOINT_PATH=/data/checkpoints
ENV DEVICE=cuda

CMD ["python3", "/app/main.py", "--port", "8085"]
