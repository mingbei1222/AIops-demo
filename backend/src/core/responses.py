"""
统一响应格式，与 api-contracts.md 对齐：
  成功  {"code": 200, "message": "success", "data": ...}
  错误  {"code": 400, "message": "参数错误",  "data": null}
  分页  {"code": 200, "message": "success", "data": {"items": [...], "total": N, "page": N, "page_size": N}}
"""

from typing import Any

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from src.core.exceptions import AppError


def ok(data: Any = None, message: str = "success", code: int = 200) -> JSONResponse:
    return JSONResponse(
        status_code=code,
        content={"code": code, "message": message, "data": data},
    )


def fail(message: str = "error", code: int = 400) -> JSONResponse:
    return JSONResponse(
        status_code=code,
        content={"code": code, "message": message, "data": None},
    )


def paginated(
    items: list[Any],
    total: int,
    page: int = 1,
    page_size: int = 20,
) -> JSONResponse:
    return JSONResponse(
        status_code=200,
        content={
            "code": 200,
            "message": "success",
            "data": {
                "items": items,
                "total": total,
                "page": page,
                "page_size": page_size,
            },
        },
    )


async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.code,
        content={"code": exc.code, "message": exc.message, "data": None},
    )


async def http_exception_handler(_request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": str(exc.detail), "data": None},
    )


async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    messages = "; ".join(
        f"{'.'.join(str(l) for l in e['loc'])}: {e['msg']}" for e in exc.errors()
    )
    return JSONResponse(
        status_code=422,
        content={"code": 422, "message": messages, "data": None},
    )


async def generic_exception_handler(_request: Request, exc: Exception):
    from pycore.core import get_logger
    get_logger().exception(f"Unhandled error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"code": 500, "message": "服务器内部错误", "data": None},
    )
