from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.api.v1.router import router
from app.core.config import Settings
from app.core.logging import configure_logging
from app.database.engine import build_engine
from app.services.animation_providers import build_animation_planner
from app.services.director_providers import build_director_planner


def create_app(settings: Settings | None = None) -> FastAPI:
    config = settings or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        configure_logging(config.data_root, config.log_level)
        engine = build_engine(config.data_root)
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            app.state.engine = engine
            app.state.data_root = config.data_root
            yield
        finally:
            engine.dispose()

    app = FastAPI(title="Vantora Studio API", version="0.1.0", lifespan=lifespan)
    app.state.animation_planner = build_animation_planner(config)
    app.state.director_planner = build_director_planner(config)
    # Local desktop UI origins only; do not allow arbitrary websites.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:1420",
            "http://localhost:1420",
            "tauri://localhost",
            "http://tauri.localhost",
        ],
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "X-Filename"],
    )
    app.include_router(router)
    return app

app = create_app()
