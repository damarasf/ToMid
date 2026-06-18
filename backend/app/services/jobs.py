"""Orkestrasi pipeline + manajemen job + CLEANUP.

Pipeline: acquire -> preprocess -> transcribe -> analyze -> cleanup.
Job disimpan in-memory (MVP). Cleanup audio mentah DIJAMIN lewat blok try/finally.
"""

from __future__ import annotations

import base64
import logging
import shutil
import uuid
from pathlib import Path
from typing import Optional

from ..core.config import settings
from ..core.paths import make_work_dir, results_dir, safe_filename, sweep_old_results
from . import downloader
from .analyzer import analyze
from .preprocess import to_wav_16k_mono
from .transcriber import transcribe

log = logging.getLogger(__name__)

# Store job in-memory: job_id -> dict. Siap diganti Redis nanti.
_JOBS: dict[str, dict] = {}


def new_job_id() -> str:
    return uuid.uuid4().hex[:8]


def get_job(job_id: str) -> Optional[dict]:
    return _JOBS.get(job_id)


def set_processing(job_id: str) -> None:
    _JOBS[job_id] = {"status": "processing", "stage": "queued", "progress": 5}


def _update(job_id: str, *, stage: str, progress: int) -> None:
    """Perbarui tahap & progres job (dipantau frontend via polling)."""
    job = _JOBS.setdefault(job_id, {"status": "processing"})
    job.update(stage=stage, progress=progress)
    log.info("Job %s -> %s (%d%%)", job_id, stage, progress)


def run_pipeline(
    job_id: str,
    *,
    source_type: str,
    source_value: str,
    original_name: Optional[str],
    device: str,
) -> dict:
    """Jalankan seluruh pipeline untuk satu job.

    Args:
        source_type: "upload" atau "url".
        source_value: path file upload (str) ATAU url.
        original_name: nama asli upload (untuk penamaan MIDI).

    Mengembalikan dict state job final (juga disimpan di _JOBS[job_id]).
    """
    set_processing(job_id)
    # Sapu hasil lama secara best-effort tiap kali job baru jalan.
    sweep_old_results(settings.job_ttl_sec)

    work_dir = make_work_dir(job_id)
    try:
        # --- 1. Acquire ---
        if source_type == "url":
            _update(job_id, stage="downloading", progress=15)
            raw_path, title = downloader.download_audio(source_value, work_dir)
            source_label = downloader.detect_platform(source_value)
            display_name = title
        else:
            raw_path = Path(source_value)
            if not raw_path.exists():
                raise ValueError("Berkas upload tidak ditemukan di server.")
            source_label = "upload"
            display_name = original_name or raw_path.stem

        # --- 2. Preprocess -> WAV 16k mono ---
        _update(job_id, stage="preprocessing", progress=35)
        wav_path = to_wav_16k_mono(raw_path, work_dir)

        # --- 3. Transcribe (ByteDance -> fallback basic-pitch) ---
        _update(job_id, stage="transcribing", progress=60)
        midi_out = results_dir() / f"{job_id}.mid"
        engine_used = transcribe(wav_path, midi_out, device=device)

        # --- 4. Analyze ---
        _update(job_id, stage="analyzing", progress=90)
        metrics = analyze(midi_out)

        midi_b64 = base64.b64encode(midi_out.read_bytes()).decode("ascii")
        metadata = {
            "filename": f"{safe_filename(display_name)}.mid",
            "source": source_label,
            **metrics,
        }

        _JOBS[job_id] = {
            "status": "completed",
            "stage": "completed",
            "progress": 100,
            "engine_used": engine_used,
            "metadata": metadata,
            "midi_path": str(midi_out),
            "midi_base64": midi_b64,
            "download_url": f"/api/jobs/{job_id}/download",
            "error": None,
        }
        log.info("Job %s selesai (engine=%s).", job_id, engine_used)

    except ValueError as exc:
        # Error input/validasi (URL/file korup) -> pesan langsung ke user.
        log.warning("Job %s gagal (input): %s", job_id, exc)
        _JOBS[job_id] = {"status": "failed", "stage": "failed", "progress": 100, "error": str(exc)}
    except Exception as exc:  # noqa: BLE001 — tangkap kegagalan internal/AI
        log.exception("Job %s gagal (internal).", job_id)
        _JOBS[job_id] = {
            "status": "failed",
            "stage": "failed",
            "progress": 100,
            "error": f"Kegagalan internal: {exc}",
        }
    finally:
        # --- 5. CLEANUP: hapus SEMUA audio mentah & WAV sementara ---
        shutil.rmtree(work_dir, ignore_errors=True)
        # File upload mentah bisa berada di luar work_dir -> hapus juga.
        if source_type == "upload":
            try:
                Path(source_value).unlink(missing_ok=True)
            except OSError:
                log.warning("Gagal menghapus file upload sementara: %s", source_value)

    return _JOBS[job_id]
