"""Entry point FastAPI — bootstrap app, CORS, dan registrasi router."""

from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .routers import health, transcribe

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

app = FastAPI(
    title="AI Piano-to-MIDI Transcriber",
    description="Transkripsi rekaman piano (file/URL) menjadi MIDI + metadata musik.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api")
app.include_router(transcribe.router, prefix="/api")


@app.get("/", include_in_schema=False)
def root() -> dict:
    return {
        "name": "AI Piano-to-MIDI Transcriber API",
        "docs": "/docs",
        "health": "/api/health",
    }
