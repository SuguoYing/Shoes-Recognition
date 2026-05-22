"""
Server-Sent Events (SSE) 管理模块

本模块实现了服务器推送事件（SSE）的管理功能，用于实时向客户端推送分析进度。

核心功能:
    1. 事件订阅: 客户端订阅特定任务的进度事件
    2. 事件推送: 服务端推送进度更新事件
    3. 事件生成: 生成 SSE 格式的事件流
    4. 心跳保活: 定期发送心跳事件保持连接

应用场景:
    - 鞋子分析进度实时更新
    - 长时间任务的进度反馈
    - 多任务并发时的独立进度跟踪

SSE 协议格式:
    event: {event_type}
    data: {json_payload}
    
    示例:
    event: progress
    data: {"task_id": "xxx", "progress": 50, "message": "正在分析颜色..."}

主要组件:
    - ProgressEvent: 进度事件数据类
    - SSEEventManager: SSE 事件管理器类
    - get_sse_manager: 获取管理器单例的工厂函数
"""

import asyncio
import logging
from typing import Dict, Optional, Any, AsyncGenerator
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class ProgressEvent:
    """
    进度事件数据类
    
    表示一个 SSE 进度事件，包含事件类型、任务 ID、进度信息等。
    
    属性:
        event_type: 事件类型（如 "progress", "complete", "error"）
        task_id: 任务唯一标识符
        stage: 当前阶段名称（可选）
        progress: 进度百分比 0-100（可选）
        message: 进度消息（可选）
        status: 任务状态（可选）
        data: 附加数据字典（可选）
        timestamp: 事件时间戳（自动生成）
    
    事件类型:
        - progress: 进度更新事件
        - complete: 任务完成事件
        - error: 错误事件
        - heartbeat: 心跳事件
    
    示例:
        event = ProgressEvent(
            event_type="progress",
            task_id="task-123",
            stage="color_analysis",
            progress=50,
            message="正在分析颜色..."
        )
    """
    event_type: str
    task_id: str
    stage: Optional[str] = None
    progress: Optional[int] = None
    message: Optional[str] = None
    status: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    timestamp: datetime = None

    def __post_init__(self):
        """
        初始化后处理
        
        如果未提供时间戳，自动设置为当前 UTC 时间。
        """
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()

    def to_sse_message(self) -> str:
        """
        转换为 SSE 消息格式
        
        将事件对象转换为符合 SSE 协议的字符串格式。
        
        返回:
            SSE 格式的字符串:
            "event: {event_type}\\ndata: {json_payload}\\n\\n"
        
        示例:
            >>> event = ProgressEvent("progress", "task-123", progress=50)
            >>> event.to_sse_message()
            'event: progress\\ndata: {"task_id": "task-123", "progress": 50, ...}\\n\\n'
        """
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
    """
    SSE 事件管理器类
    
    管理所有 SSE 连接和事件推送，使用单例模式确保全局唯一实例。
    
    属性:
        _queues: 任务 ID 到事件队列的映射字典
        _lock: 异步锁，用于线程安全的队列操作
    
    方法:
        subscribe: 订阅任务事件
        unsubscribe: 取消订阅
        push_event: 异步推送事件
        push_event_sync: 同步推送事件
        event_generator: 事件生成器（用于 FastAPI 响应）
    
    设计模式:
        - 单例模式: 确保全局只有一个管理器实例
        - 发布-订阅模式: 每个任务有独立的事件队列
    
    示例:
        manager = get_sse_manager()
        
        # 客户端订阅
        async for event in manager.event_generator("task-123"):
            yield event
        
        # 服务端推送
        event = ProgressEvent("progress", "task-123", progress=50)
        await manager.push_event(event)
    """
    
    # 单例实例
    _instance: Optional['SSEEventManager'] = None
    # 事件队列字典
    _queues: Dict[str, asyncio.Queue]
    # 异步锁
    _lock: asyncio.Lock

    def __new__(cls):
        """
        单例模式实现
        
        确保全局只有一个 SSEEventManager 实例。
        
        返回:
            SSEEventManager 单例实例
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._queues = {}
            cls._instance._lock = asyncio.Lock()
        return cls._instance

    async def subscribe(self, task_id: str) -> asyncio.Queue:
        """
        订阅任务事件
        
        为指定任务创建事件队列，客户端通过该队列接收事件。
        
        参数:
            task_id: 任务唯一标识符
        
        返回:
            该任务的事件队列（asyncio.Queue）
        
        注意:
            如果任务已存在队列，返回现有队列；
            否则创建新队列。
        """
        async with self._lock:
            if task_id not in self._queues:
                self._queues[task_id] = asyncio.Queue()
            return self._queues[task_id]

    async def unsubscribe(self, task_id: str):
        """
        取消订阅任务事件
        
        删除指定任务的事件队列，释放资源。
        
        参数:
            task_id: 任务唯一标识符
        
        注意:
            应在客户端断开连接或任务完成时调用。
        """
        async with self._lock:
            if task_id in self._queues:
                del self._queues[task_id]

    async def push_event(self, event: ProgressEvent):
        """
        异步推送事件
        
        将事件推送到对应任务的事件队列中。
        
        参数:
            event: 要推送的进度事件对象
        
        行为:
            - 如果任务队列存在，将事件放入队列
            - 如果任务队列不存在，记录调试日志（不报错）
        
        注意:
            此方法是异步的，应在异步上下文中调用。
        """
        async with self._lock:
            if event.task_id in self._queues:
                await self._queues[event.task_id].put(event)
                logger.debug(f"SSE事件推送: task={event.task_id}, type={event.event_type}, progress={event.progress}")
            else:
                logger.debug(f"SSE队列不存在: task={event.task_id}")

    def push_event_sync(self, event: ProgressEvent):
        """
        同步推送事件
        
        在同步上下文中推送事件，用于非异步代码调用。
        
        参数:
            event: 要推送的进度事件对象
        
        行为:
            - 获取当前事件循环
            - 如果循环正在运行，创建异步任务
            - 如果循环未运行，同步执行
        
        注意:
            此方法用于在同步代码中推送事件，
            如回调函数、信号处理器等。
        """
        if event.task_id in self._queues:
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    # 事件循环正在运行，创建异步任务
                    asyncio.create_task(self._queues[event.task_id].put(event))
                else:
                    # 事件循环未运行，同步执行
                    loop.run_until_complete(self._queues[event.task_id].put(event))
                logger.debug(f"SSE事件推送: task={event.task_id}, type={event.event_type}")
            except Exception as e:
                logger.warning(f"SSE事件推送失败: {e}")

    async def event_generator(self, task_id: str, timeout: int = 600) -> AsyncGenerator[str, None]:
        """
        事件生成器
        
        生成 SSE 格式的事件流，用于 FastAPI 的 StreamingResponse。
        
        参数:
            task_id: 任务唯一标识符
            timeout: 超时时间（秒），默认 600 秒
        
        返回:
            异步生成器，产出 SSE 格式的字符串
        
        工作流程:
            1. 订阅任务事件队列
            2. 循环等待事件:
                - 收到事件: 转换为 SSE 格式并产出
                - 超时: 发送心跳事件保持连接
                - 收到 complete/error 事件: 结束生成
            3. 取消订阅
        
        心跳机制:
            当等待事件超时时，发送心跳事件:
            "event: heartbeat\\ndata: {"task_id": "xxx"}\\n\\n"
        
        示例:
            from fastapi import FastAPI
            from fastapi.responses import StreamingResponse
            
            app = FastAPI()
            
            @app.get("/progress/{task_id}")
            async def progress(task_id: str):
                manager = get_sse_manager()
                return StreamingResponse(
                    manager.event_generator(task_id),
                    media_type="text/event-stream"
                )
        """
        queue = await self.subscribe(task_id)
        try:
            while True:
                try:
                    # 等待事件，超时则发送心跳
                    event = await asyncio.wait_for(queue.get(), timeout=timeout)
                    yield event.to_sse_message()

                    # 如果是完成或错误事件，结束生成
                    if event.event_type in ("complete", "error"):
                        break
                except asyncio.TimeoutError:
                    # 超时，发送心跳事件
                    yield f"event: heartbeat\ndata: {{\"task_id\": \"{task_id}\"}}\n\n"
        finally:
            # 确保取消订阅
            await self.unsubscribe(task_id)


# ==================== 全局单例 ====================
_sse_manager: Optional[SSEEventManager] = None


def get_sse_manager() -> SSEEventManager:
    """
    获取 SSE 事件管理器单例
    
    工厂函数，确保全局只创建一个管理器实例。
    
    返回:
        SSEEventManager 单例实例
    
    示例:
        manager = get_sse_manager()
        
        # 推送事件
        event = ProgressEvent("progress", "task-123", progress=50)
        await manager.push_event(event)
        
        # 订阅事件
        async for sse_message in manager.event_generator("task-123"):
            # 发送给客户端
            pass
    """
    global _sse_manager
    if _sse_manager is None:
        _sse_manager = SSEEventManager()
    return _sse_manager
