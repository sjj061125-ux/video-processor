# Video Processor - 视频自动处理网站

中文视频 → 英文/越南语配音 + 双语字幕，本地一键运行。

## 功能

- **完整处理**：语音识别 → 去静音切段 → AI 翻译 → 双语字幕 → 配音 → 合成
- **仅剪辑**：去静音 + 翻译 + 字幕（不配音）
- **仅配音**：翻译 + 配音（不切段）
- **翻译语言**：越南语 / 英语，可切换
- **音色管理**：上传参考音频，Edge TTS 高保真合成
- **在线编辑**：字幕编辑器、片段编辑器

## 技术栈

| 层 | 技术 |
|---|------|
| 前端 | Next.js 16 + React + TypeScript + TailwindCSS |
| 后端 | Python FastAPI + Celery + Redis |
| 语音识别 | faster-whisper (large-v3) |
| 翻译 | DeepSeek API (OpenAI 兼容) |
| 配音 | Microsoft Edge TTS (免费) |
| 字幕 | ASS 格式，FFmpeg 合成 |
| 数据库 | SQLite |

## 快速开始

### 环境要求

- Windows 11（或 Linux + WSL2）
- Python 3.10+
- Node.js 18+
- Redis（Windows: `winget install Redis`）
- FFmpeg（`winget install ffmpeg`）

### 安装

```bash
# 1. 后端依赖
cd backend
pip install -r requirements.txt

# 2. 配置
cp .env.example .env
# 编辑 .env，填入 DeepSeek API Key（https://platform.deepseek.com）

# 3. 前端依赖
cd ../frontend
npm install

# 4. 启动服务
# 终端1: Redis
redis-server

# 终端2: 后端
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# 终端3: Celery Worker
cd backend
python -m celery -A worker.celery_app worker --loglevel=info --pool=solo

# 终端4: 前端
cd frontend
npm run dev
```

打开 http://localhost:3000

### 配音引擎

默认使用 **Edge TTS**（免费，无需 API Key）：
- 越南语：`vi-VN-HoaiMyNeural`（女声）
- 英语：`en-US-JennyNeural`（女声）

可选本地部署 **Fish Speech 1.5**（支持音色克隆，需要 Docker/WSL）：
```bash
# 见 services/voice-server/Dockerfile
cd services/voice-server
docker compose up
```

## 项目结构

```
zdjj/
├── frontend/               # Next.js 前端 (:3000)
│   └── src/app/
│       ├── page.tsx         # 首页（上传 + 模式选择）
│       ├── tasks/           # 任务列表
│       ├── task/[id]/       # 任务详情（进度/字幕/片段编辑）
│       ├── voices/          # 音色管理
│       └── settings/        # 设置页
├── backend/                # FastAPI 后端 (:8000)
│   ├── app/
│   │   ├── api/             # REST API
│   │   ├── services/        # 翻译、字幕、配音服务
│   │   ├── models/          # SQLAlchemy 模型
│   │   └── utils/           # FFmpeg 工具
│   ├── worker/tasks/        # Celery 流水线任务
│   └── storage/             # 运行时文件（gitignore）
├── services/voice-server/   # Fish Speech 微服务（可选）
│   ├── main.py
│   ├── Dockerfile
│   └── docker-compose.yml
└── scripts/                 # 安装/启动脚本
```

## 流水线

```
上传视频 → 提取音频 → Whisper 识别 → 去静音 → 切段
→ DeepSeek 翻译（中→英/越）→ ASS 双语字幕
→ Edge TTS 配音 → FFmpeg 合成 → 下载
```

三种模式可选，每步实时 WebSocket 推送进度。

## License

MIT
