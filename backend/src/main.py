from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from pycore.core import Logger, LoggerConfig, LogLevel, get_logger
from pycore.api import APIServer, APIConfig

from src.api.routes.auth import router as auth_router
from src.api.routes.conversation import router as conversation_router
from src.api.routes.knowledge import router as knowledge_router
from src.api.routes.sse import router as sse_router
from src.api.routes.preflight import router as preflight_router
from src.core.config import settings
from src.core.exceptions import AppError
from src.core.responses import (
    app_error_handler,
    http_exception_handler,
    validation_exception_handler,
    generic_exception_handler,
)
from src.db.session import init_db, close_db

Logger.configure(LoggerConfig(
    level=LogLevel.DEBUG if settings.debug else LogLevel.INFO,
    app_name="pgsupport",
    json_format=False,
))
logger = get_logger()

server = APIServer(APIConfig(
    title="PG Support API",
    version="1.0.0",
    host=settings.host,
    port=settings.port,
    debug=settings.debug,
    cors_origins=settings.cors_origins,
))

server.on_startup(init_db)
server.on_shutdown(close_db)

app = server.app

app.add_exception_handler(AppError, app_error_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

server.include_router(auth_router)
server.include_router(preflight_router)
server.include_router(knowledge_router)
server.include_router(sse_router)
server.include_router(conversation_router)
