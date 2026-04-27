"""
SSE 订阅中心：每个已连接用户一个或多个 asyncio.Queue，业务侧调用 publish_to_user 推送事件。
后续工单/消息模块在状态变更时调用 get_sse_hub().publish_to_user(...)。
"""

from __future__ import annotations

import asyncio
from typing import Any

_lock = asyncio.Lock()
_hub: SseHub | None = None


class SseHub:
    def __init__(self) -> None:
        self._user_queues: dict[int, list[asyncio.Queue[dict[str, Any]]]] = {}

    async def subscribe(self, user_id: int) -> asyncio.Queue[dict[str, Any]]:
        q: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=256)
        async with _lock:
            self._user_queues.setdefault(user_id, []).append(q)
        return q

    async def unsubscribe(self, user_id: int, q: asyncio.Queue[dict[str, Any]]) -> None:
        async with _lock:
            lst = self._user_queues.get(user_id)
            if not lst:
                return
            if q in lst:
                lst.remove(q)
            if not lst:
                self._user_queues.pop(user_id, None)

    async def publish_to_user(self, user_id: int, payload: dict[str, Any]) -> None:
        async with _lock:
            queues = list(self._user_queues.get(user_id, []))
        for q in queues:
            try:
                q.put_nowait(payload)
            except asyncio.QueueFull:
                pass


def get_sse_hub() -> SseHub:
    global _hub
    if _hub is None:
        _hub = SseHub()
    return _hub
