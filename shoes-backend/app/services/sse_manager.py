import asyncio
import logging
from typing import Dict, Optional, Any, AsyncGenerator
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ProgressEvent:
    event_type: str
    task_id: str
    stage: Optional[str] = None
    progress: Optional[int] = None
    message: Optional[str] = None
    status: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()

    def to_sse_message(self) -> str:
        payload = {
            "task_id": self.task_id,
            "stage": self.stage,
            "progress": self.progress,
            "message": self.message,
            "status": self.status,
            "data": self.data,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None
        }
        import json
        data_str = json.dumps(payload, ensure_ascii=False)
        return f"event: {self.event_type}\ndata: {data_str}\n\n"


class SSEEventManager:
    _instance: Optional['SSEEventManager'] = None
    _queues: Dict[str, asyncio.Queue]
    _lock: asyncio.Lock

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._queues = {}
            cls._instance._lock = asyncio.Lock()
        return cls._instance

    async def subscribe(self, task_id: str) -> asyncio.Queue:
        async with self._lock:
            if task_id not in self._queues:
                self._queues[task_id] = asyncio.Queue()
            return self._queues[task_id]

    async def unsubscribe(self, task_id: str):
        async with self._lock:
            if task_id in self._queues:
                del self._queues[task_id]

    async def push_event(self, event: ProgressEvent):
        async with self._lock:
            if event.task_id in self._queues:
                await self._queues[event.task_id].put(event)
                logger.debug(f"SSE事件推送: task={event.task_id}, type={event.event_type}, progress={event.progress}")
            else:
                logger.debug(f"SSE队列不存在: task={event.task_id}")

    def push_event_sync(self, event: ProgressEvent):
        if event.task_id in self._queues:
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.create_task(self._queues[event.task_id].put(event))
                else:
                    loop.run_until_complete(self._queues[event.task_id].put(event))
                logger.debug(f"SSE事件推送: task={event.task_id}, type={event.event_type}")
            except Exception as e:
                logger.warning(f"SSE事件推送失败: {e}")

    async def event_generator(self, task_id: str, timeout: int = 600) -> AsyncGenerator[str, None]:
        queue = await self.subscribe(task_id)
        try:
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=timeout)
                    yield event.to_sse_message()

                    if event.event_type in ("complete", "error"):
                        break
                except asyncio.TimeoutError:
                    yield f"event: heartbeat\ndata: {{\"task_id\": \"{task_id}\"}}\n\n"
        finally:
            await self.unsubscribe(task_id)


_sse_manager: Optional[SSEEventManager] = None


def get_sse_manager() -> SSEEventManager:
    global _sse_manager
    if _sse_manager is None:
        _sse_manager = SSEEventManager()
    return _sse_manager
