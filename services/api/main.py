"""FastAPI application factory and exception handlers."""

import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from services.api.deps import AppContainer, build_container
from services.api.routes import chat, health, ingest, voice
from shared.errors import AppError
from shared.logging import configure_logging, request_id_ctx
from shared.schemas import ErrorDetail, ErrorEnvelope
from shared.settings import Settings, get_settings


def create_app(settings: Settings | None = None, container: AppContainer | None = None) -> FastAPI:
    cfg = settings or get_settings()
    configure_logging(cfg.log_level)

    app = FastAPI(
        title="NSBM Faculty of Computing Bot API",
        version="1.0.0",
        description="Text + Voice RAG assistant with deterministic scope guardrails.",
    )
    app.state.container = container or build_container(cfg)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def correlation_id_middleware(request: Request, call_next):
        req_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        token = request_id_ctx.set(req_id)
        try:
            response = await call_next(request)
            response.headers["X-Request-ID"] = req_id
            return response
        finally:
            request_id_ctx.reset(token)

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        req_id = request_id_ctx.get()
        body = ErrorEnvelope(error=ErrorDetail(code=exc.code, message=exc.message, request_id=req_id))
        return JSONResponse(status_code=exc.status_code, content=body.model_dump(), headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        req_id = request_id_ctx.get()
        body = ErrorEnvelope(
            error=ErrorDetail(code="validation_error", message=str(exc), request_id=req_id)
        )
        return JSONResponse(status_code=422, content=body.model_dump())

    app.include_router(health.router)
    app.include_router(chat.router)
    app.include_router(voice.router)
    app.include_router(ingest.router)
    return app


app = create_app()
