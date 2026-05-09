import json
from typing import Dict, Set

from fastapi import WebSocket, WebSocketDisconnect


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, task_id: str):
        await websocket.accept()
        if task_id not in self.active_connections:
            self.active_connections[task_id] = set()
        self.active_connections[task_id].add(websocket)

    def disconnect(self, websocket: WebSocket, task_id: str):
        if task_id in self.active_connections:
            self.active_connections[task_id].discard(websocket)
            if not self.active_connections[task_id]:
                del self.active_connections[task_id]

    async def send_update(self, task_id: str, data: dict):
        if task_id in self.active_connections:
            message = json.dumps(data)
            disconnected = set()
            for ws in self.active_connections[task_id]:
                try:
                    await ws.send_text(message)
                except Exception:
                    disconnected.add(ws)
            for ws in disconnected:
                self.disconnect(ws, task_id)


manager = ConnectionManager()


async def websocket_endpoint(websocket: WebSocket, task_id: str):
    await manager.connect(websocket, task_id)
    try:
        import asyncio
        import redis.asyncio as aioredis
        from config import settings

        r = aioredis.from_url(settings.celery_broker_url)
        pubsub = r.pubsub()
        await pubsub.subscribe(f"task:{task_id}")

        async def listen_redis():
            async for message in pubsub.listen():
                if message["type"] == "message":
                    data = message["data"]
                    if isinstance(data, bytes):
                        data = data.decode()
                    await manager.send_update(task_id, json.loads(data))

        async def listen_ws():
            while True:
                await websocket.receive_text()

        await asyncio.gather(listen_redis(), listen_ws())
    except WebSocketDisconnect:
        pass
    finally:
        await pubsub.unsubscribe(f"task:{task_id}")
        await r.close()
        manager.disconnect(websocket, task_id)
