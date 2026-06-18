"""Endpoint health check."""

from __future__ import annotations

import shutil

from fastapi import APIRouter

from ..services.transcriber import probe_engine

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    """Status server, engine AI tersedia, dan ketersediaan FFmpeg."""
    return {
        "status": "ok",
        "engine": probe_engine(),
        "ffmpeg": shutil.which("ffmpeg") is not None,
    }
