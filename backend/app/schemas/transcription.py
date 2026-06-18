"""Skema Pydantic untuk request & response transkripsi."""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field

JobStatus = Literal["processing", "completed", "failed"]


class URLRequest(BaseModel):
    """Body untuk transkripsi via URL (alternatif form-field `url`)."""

    url: str = Field(..., description="URL YouTube atau SoundCloud.")


class SongMetadata(BaseModel):
    """Metrik lagu hasil analisis pretty_midi."""

    filename: str = Field(..., description="Nama file MIDI yang disarankan.")
    duration_sec: float = Field(..., description="Durasi lagu (detik).")
    bpm: float = Field(..., description="Estimasi tempo (beat per menit).")
    key: str = Field(..., description="Estimasi nada dasar, mis. 'C# minor'.")
    total_notes: int = Field(..., description="Total not pada MIDI.")
    source: str = Field(..., description="Sumber audio: upload | youtube | soundcloud.")


class TranscribeResponse(BaseModel):
    """Response endpoint POST /api/transcribe."""

    job_id: str
    status: JobStatus
    stage: Optional[str] = Field(None, description="Tahap pipeline saat ini.")
    progress: int = Field(0, ge=0, le=100, description="Persentase progres 0-100.")
    engine_used: Optional[str] = Field(
        None, description="Engine AI yang dipakai: bytedance | basic-pitch."
    )
    metadata: Optional[SongMetadata] = None
    midi_base64: Optional[str] = Field(
        None, description="Isi file .mid dalam base64 (untuk player frontend)."
    )
    download_url: Optional[str] = None
    error: Optional[str] = None


class JobStatusResponse(BaseModel):
    """Response endpoint GET /api/jobs/{job_id}."""

    job_id: str
    status: JobStatus
    stage: Optional[str] = Field(
        None, description="Tahap pipeline saat ini, mis. 'transcribing'."
    )
    progress: int = Field(0, ge=0, le=100, description="Persentase progres 0-100.")
    engine_used: Optional[str] = None
    metadata: Optional[SongMetadata] = None
    midi_base64: Optional[str] = None
    download_url: Optional[str] = None
    error: Optional[str] = None
