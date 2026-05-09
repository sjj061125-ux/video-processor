## 思维原则
所有决策从问题本质出发，不因「惯例如此」照搬。
回到问题本身：要解决什么？最直接的路径是什么？从零设计会怎么做？不要谄媚。
不要夸我的想法好、不要说「这是个很好的问题」、不要开头加「当然可以」。
给我真实判断，方案有问题直接指出来。发现更好的做法直接说，不用等我问。

## 约束先行
无论开发项目还是知识管理项目，第一步永远是建规则：新项目先写CLAUDE.md，新目录先定结构约定（什么放哪、怎么命名、何时清理）。
没有规范的工作空间不动手。已有规范的项目，严格遵守其 CLAUDE.md 中的约定。需要调整规范时先改文档、再改实践，不要反过来。

## 沟通方式
默认中文，代码、命令、变量名用英文。
结论先行，再给理由，不要先铺垫背景。
遇到模糊需求，先给最合理的方案，再问要不要调整。

## 项目概述
视频自动处理网站：上传中文视频 → 自动去静音/切段/翻译/生成双语字幕/越南语配音 → 输出成品视频。

## 目录结构约定
```
zdjj/
├── frontend/          # Next.js 前端（端口 3000）
├── backend/           # Python FastAPI 后端（端口 8000）
│   ├── app/           # API、模型、服务
│   ├── worker/        # Celery 异步任务
│   └── storage/       # 运行时文件（gitignore）
├── models/            # AI 模型文件（gitignore）
├── scripts/           # 启动/环境脚本
└── tests/             # 测试
```

## 编码规范
- 前端：TypeScript strict，函数组件，TailwindCSS 样式
- 后端：Python 3.10+，类型注解，async/await
- 文件命名：kebab-case（前端），snake_case（后端）
- API：RESTful，JSON 响应，WebSocket 推送进度
- 数据库：SQLite + SQLAlchemy，UUID 主键
- 异步任务：Celery + Redis，任务状态存数据库

## 开发顺序
严格按 Phase 1→2→3→4→5→6→7 执行，每阶段完成后验证再进入下一阶段。
最小可用版本（无配音）：Phase 1→2→3→4→6。

## 运行时目录（自动生成，不提交）
- `backend/storage/uploads/`    # 上传的原始视频
- `backend/storage/audio/`      # 提取的音频
- `backend/storage/segments/`   # 切段音频
- `backend/storage/subtitles/`  # ASS 字幕文件
- `backend/storage/outputs/`    # 最终输出视频
