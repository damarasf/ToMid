"""Helper manajemen path & file sementara — STRICT cross-platform.

Semua operasi path WAJIB lewat modul ini agar konsisten di Windows & macOS.
Tidak ada literal separator (`/`, `\\`) atau temp dir hardcoded (`/tmp`, `C:\\Temp`).
"""

from __future__ import annotations

import re
import tempfile
import time
from pathlib import Path

# Prefix nama folder/berkas sementara milik aplikasi ini.
TMP_PREFIX = "tomid_"

# Nama folder hasil MIDI di dalam temp dir sistem.
RESULTS_DIRNAME = "tomid_results"


def temp_root() -> Path:
    """Direktori temp sistem (cross-platform)."""
    return Path(tempfile.gettempdir())


def make_work_dir(job_id: str) -> Path:
    """Buat working dir unik per job untuk audio mentah & WAV sementara."""
    return Path(tempfile.mkdtemp(prefix=f"{TMP_PREFIX}{job_id}_"))


def results_dir() -> Path:
    """Folder penyimpanan MIDI hasil (dibuat bila belum ada)."""
    d = temp_root() / RESULTS_DIRNAME
    d.mkdir(parents=True, exist_ok=True)
    return d


def upload_temp_path(job_id: str, suffix: str) -> Path:
    """Path sementara untuk menyimpan file upload mentah."""
    return temp_root() / f"{TMP_PREFIX}upload_{job_id}{suffix}"


def safe_filename(name: str, fallback: str = "transcription") -> str:
    """Bersihkan string menjadi nama file aman lintas-platform (tanpa ekstensi)."""
    stem = Path(name).stem.strip()
    # Buang karakter terlarang di Windows: < > : " / \ | ? *
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", stem)
    stem = re.sub(r"\s+", "_", stem).strip("._")
    return stem or fallback


def sweep_old_results(ttl_sec: int) -> int:
    """Hapus file MIDI hasil yang lebih tua dari `ttl_sec`. Kembalikan jumlah terhapus."""
    removed = 0
    now = time.time()
    d = results_dir()
    for f in d.glob("*.mid"):
        try:
            if now - f.stat().st_mtime > ttl_sec:
                f.unlink(missing_ok=True)
                removed += 1
        except OSError:
            continue
    return removed
