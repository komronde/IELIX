
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from .config import get_settings
from .database import SessionLocal, engine, init_db
from .routers import account, internal, progress, quiz, speaking, writing
from .services.audio import ffmpeg_available
from .services.gemini import close_client

settings = get_settings()

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)

log = logging.getLogger("ielix")


@asynccontextmanager
async def lifespan(_: FastAPI):
    await init_db()

    try:
        Path(settings.audio_cache_dir).mkdir(
            parents=True,
            exist_ok=True
        )
    except OSError as exc:
        log.warning(
            "Audio cache directory unavailable: %s",
            exc
        )

    if not ffmpeg_available():
        log.warning(
            "ffmpeg not found: voice recordings and compressed listening audio are disabled"
        )

    yield

    await close_client()
    await engine.dispose()


app = FastAPI(
    title="IELIX API",
    description="IELIX IELTS Preparation Platform API",
    version="1.0.0",
    lifespan=lifespan
)


if settings.cors_origin_list:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["GET", "POST", "PUT"],
        allow_headers=["Authorization", "Content-Type"],
    )


# API ROUTERS
app.include_router(account.router)
app.include_router(writing.router)
app.include_router(speaking.router)
app.include_router(quiz.router)
app.include_router(progress.router)
app.include_router(internal.router)


# HEALTH CHECK
@app.get("/api/health", tags=["system"])
async def health():
    async with SessionLocal() as session:
        await session.execute(text("SELECT 1"))

    return {
        "status": "ok",
        "message": "IELIX backend is running"
    }


# ERROR HANDLER
@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception):
    log.exception("Unhandled error: %s", exc)

    return JSONResponse(
        status_code=500,
        content={
            "detail": {
                "code": "server_error",
                "message": "Something went wrong. Please try again."
            }
        }
    )
