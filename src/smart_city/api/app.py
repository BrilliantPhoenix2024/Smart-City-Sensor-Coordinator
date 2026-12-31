"""Five read-only loopback endpoints; routes never access coordinator state."""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

from .projections import unavailable
from .runtime import Config, Runtime


def create_app(config: Config | None = None, *, publication_gate=None, capture=None):
    @asynccontextmanager
    async def lifespan(app):
        runtime = Runtime(config or Config(), publication_gate=publication_gate, capture=capture)
        app.state.runtime = runtime
        try:
            async with runtime.run():
                yield
        finally:
            runtime.publisher.close_admission()

    app = FastAPI(
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
        redirect_slashes=False,
    )

    @app.middleware("http")
    async def headers_and_errors(request: Request, call_next):
        try:
            response = await call_next(request)
        except Exception:
            response = JSONResponse({"error": "INTERNAL_ERROR"}, status_code=500)
        response.headers["Cache-Control"] = "no-store"
        return response

    async def read(request, kind, sensor_id=None):
        if (
            request.query_params
            or request.headers.get("content-length", "0") != "0"
            or "transfer-encoding" in request.headers
        ):
            return JSONResponse({"error": "UNSUPPORTED_INPUT"}, status_code=422)
        runtime = getattr(request.app.state, "runtime", None)
        if runtime is None:
            return JSONResponse(unavailable(), status_code=503)
        try:
            result = await runtime.publisher.request(kind, sensor_id)
            return Response(
                result.content, status_code=result.status, media_type="application/json"
            )
        except asyncio.CancelledError:
            raise  # Drops only this reader's interest, never publication.

    @app.get("/city/status")
    async def city(request: Request):
        return await read(request, "city")

    @app.get("/health")
    async def health(request: Request):
        return await read(request, "health")

    @app.get("/sensors")
    async def sensors(request: Request):
        return await read(request, "sensors")

    @app.get("/sensors/{sensor_id}")
    async def sensor(request: Request, sensor_id: str):
        return await read(request, "sensor", sensor_id)

    @app.get("/metrics")
    async def metrics(request: Request):
        return await read(request, "metrics")

    return app
