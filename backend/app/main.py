"""Điểm vào backend: `uvicorn app.main:app --reload --port 4000`."""

import logging
import mimetypes
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.errors import register_error_handlers
from app.jobs import JOBS
from app.routers import api_router
from app.scheduler import Scheduler

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    scheduler = Scheduler(JOBS if settings.run_scheduler else [])
    scheduler.start()
    yield
    scheduler.stop()


def create_app() -> FastAPI:
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    app = FastAPI(
        lifespan=lifespan,
        title="Online Clothing Shop API",
        version="0.2.0",
        # Trang tài liệu tự sinh để đối chiếu với docs/api/openapi.yaml (bản thiết kế chính thức)
        docs_url="/api/v1/docs",
        openapi_url="/api/v1/openapi.json",
        redoc_url=None,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.cors_origin],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_error_handlers(app)
    app.include_router(api_router, prefix="/api/v1")
    # Ảnh upload: lưu file vào upload_dir/<loại>/<tên ngẫu nhiên>, lưu DB đường dẫn "/uploads/<loại>/<tên>"
    mimetypes.add_type("image/webp", ".webp")
    app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")
    return app


app = create_app()
