"""Endpoint transkripsi: upload/URL -> MIDI + metadata, polling job, download MIDI.

Input diterima sebagai multipart/form-data dengan SALAH SATU field:
  - `file`: berkas audio .mp3/.wav, atau
  - `url` : URL YouTube/SoundCloud.

Mode sinkron (default): tunggu pipeline selesai, balas 200 + hasil lengkap.
Mode async (`?async_mode=true`): balas 202 + job_id, proses di BackgroundTasks (polling).
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import (
    APIRouter,
    BackgroundTasks,
    File,
    Form,
    HTTPException,
    Query,
    UploadFile,
)
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse

from ..core.config import settings
from ..core.paths import upload_temp_path
from ..schemas.transcription import JobStatusResponse, TranscribeResponse
from ..services import downloader, jobs

router = APIRouter(tags=["transcribe"])

# Format audio yang didukung (semua di-decode oleh ffmpeg/pydub).
ALLOWED_EXTENSIONS = {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aac"}


def _to_response(job_id: str, job: dict) -> TranscribeResponse:
    return TranscribeResponse(
        job_id=job_id,
        status=job["status"],
        stage=job.get("stage"),
        progress=job.get("progress", 0),
        engine_used=job.get("engine_used"),
        metadata=job.get("metadata"),
        midi_base64=job.get("midi_base64"),
        download_url=job.get("download_url"),
        error=job.get("error"),
    )


@router.post("/transcribe", response_model=TranscribeResponse)
async def transcribe_endpoint(
    background: BackgroundTasks,
    file: Optional[UploadFile] = File(default=None),
    url: Optional[str] = Form(default=None),
    async_mode: bool = Query(
        default=False, description="True = proses background + polling job."
    ),
) -> TranscribeResponse:
    # --- Validasi input di boundary ---
    if not file and not url:
        raise HTTPException(400, "Sertakan salah satu: berkas audio atau URL.")
    if file and url:
        raise HTTPException(400, "Kirim hanya salah satu: berkas ATAU url, bukan keduanya.")

    job_id = jobs.new_job_id()

    if url:
        if not downloader.is_supported_url(url):
            raise HTTPException(
                400, "URL tidak didukung. Hanya menerima YouTube & SoundCloud."
            )
        source_type, source_value, original_name = "url", url, None
    else:
        assert file is not None  # untuk type-checker
        ext = Path(file.filename or "").suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            supported = ", ".join(sorted(ALLOWED_EXTENSIONS))
            raise HTTPException(
                400,
                f"Format '{ext or 'tidak diketahui'}' tidak didukung. Gunakan: {supported}.",
            )

        content = await file.read()
        if len(content) > settings.max_upload_bytes:
            raise HTTPException(413, f"Ukuran file melebihi {settings.max_upload_mb} MB.")
        if not content:
            raise HTTPException(422, "Berkas audio kosong.")

        tmp_path = upload_temp_path(job_id, ext)
        tmp_path.write_bytes(content)
        source_type, source_value, original_name = "upload", str(tmp_path), file.filename

    pipeline_kwargs = {
        "source_type": source_type,
        "source_value": source_value,
        "original_name": original_name,
        "device": settings.ai_device,
    }

    # --- Mode async: jadwalkan background, balas 202 ---
    if async_mode:
        jobs.set_processing(job_id)
        background.add_task(jobs.run_pipeline, job_id, **pipeline_kwargs)
        return TranscribeResponse(
            job_id=job_id, status="processing", stage="queued", progress=5
        )

    # --- Mode sinkron: jalankan di threadpool agar event loop tak ke-block ---
    job = await run_in_threadpool(jobs.run_pipeline, job_id, **pipeline_kwargs)
    if job["status"] == "failed":
        # Pesan error sudah actionable dari pipeline.
        raise HTTPException(500, job.get("error", "Transkripsi gagal."))
    return _to_response(job_id, job)


@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
def job_status(job_id: str) -> JobStatusResponse:
    """Polling status job (untuk mode async)."""
    job = jobs.get_job(job_id)
    if not job:
        raise HTTPException(404, "Job tidak ditemukan.")
    return JobStatusResponse(
        job_id=job_id,
        status=job["status"],
        stage=job.get("stage"),
        progress=job.get("progress", 0),
        engine_used=job.get("engine_used"),
        metadata=job.get("metadata"),
        midi_base64=job.get("midi_base64"),
        download_url=job.get("download_url"),
        error=job.get("error"),
    )


@router.get("/jobs/{job_id}/download")
def download_midi(job_id: str) -> FileResponse:
    """Unduh file .mid hasil transkripsi."""
    job = jobs.get_job(job_id)
    if not job:
        raise HTTPException(404, "Job tidak ditemukan.")
    if job.get("status") != "completed":
        raise HTTPException(409, "Job belum selesai diproses.")

    midi_path = job.get("midi_path")
    if not midi_path or not Path(midi_path).exists():
        raise HTTPException(404, "File MIDI tidak lagi tersedia (mungkin sudah disapu).")

    filename = job.get("metadata", {}).get("filename", f"{job_id}.mid")
    return FileResponse(midi_path, media_type="audio/midi", filename=filename)
