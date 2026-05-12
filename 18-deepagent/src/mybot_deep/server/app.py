"""FastAPI app for websocket bridge."""

from __future__ import annotations

from fastapi import FastAPI, WebSocket


def create_app(context) -> FastAPI:
    app = FastAPI(title="my-bot-deep server")

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket) -> None:
        await websocket.accept()
        if context.websocket_worker is None:
            await websocket.close(code=1013, reason="WebSocket worker unavailable")
            return
        await context.websocket_worker.handle_connection(websocket)

    return app

