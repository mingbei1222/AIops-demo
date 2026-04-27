import asyncio
import json

from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse

from src.api.deps import get_sse_user
from src.db.models import User

HEARTBEAT_SEC = 30.0

router = APIRouter(prefix="/api/sse", tags=["sse"])


def _sse_line(payload: dict) -> str:
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


async def _event_stream(request: Request, user: User):
    from src.services.sse_hub import get_sse_hub

    hub = get_sse_hub()
    queue = await hub.subscribe(user.id)
    try:
        yield _sse_line({"type": "ping"})
        while True:
            if await request.is_disconnected():
                break
            try:
                msg = await asyncio.wait_for(queue.get(), timeout=HEARTBEAT_SEC)
                yield _sse_line(msg)
            except asyncio.TimeoutError:
                yield _sse_line({"type": "ping"})
    finally:
        await hub.unsubscribe(user.id, queue)


@router.get("/connect")
async def sse_connect(request: Request, user: User = Depends(get_sse_user)):
    return StreamingResponse(
        _event_stream(request, user),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
