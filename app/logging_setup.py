import logging, sys, structlog, uuid, time
from typing import Any, Mapping

def configure_logging():
    structlog.configure(
        processors=[
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
    )
    logging.basicConfig(level=logging.INFO)

def request_id_middleware(app):
    from starlette.middleware.base import BaseHTTPMiddleware
    import structlog
    logger = structlog.get_logger()
    class MW(BaseHTTPMiddleware):
        async def dispatch(self, request, call_next):
            rid = request.headers.get("X-Request-ID", str(uuid.uuid4()))
            start = time.time()
            response = await call_next(request)
            response.headers["X-Request-ID"] = rid
            logger.info("http_access", method=request.method, path=request.url.path, status=response.status_code, took_ms=int((time.time()-start)*1000), request_id=rid)
            return response
    app.add_middleware(MW)
