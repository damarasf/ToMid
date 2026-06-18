"""Akuisisi audio dari URL (YouTube / SoundCloud) via yt-dlp.

Deteksi platform secara pintar, lalu unduh stream audio terbaik ke working dir job.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

import yt_dlp

log = logging.getLogger(__name__)

_YOUTUBE_RE = re.compile(r"(?:youtube\.com/|youtu\.be/)", re.IGNORECASE)
_SOUNDCLOUD_RE = re.compile(r"soundcloud\.com/", re.IGNORECASE)


def detect_platform(url: str) -> str:
    """Kembalikan 'youtube', 'soundcloud', atau 'unknown'."""
    if not url or not isinstance(url, str):
        return "unknown"
    if _YOUTUBE_RE.search(url):
        return "youtube"
    if _SOUNDCLOUD_RE.search(url):
        return "soundcloud"
    return "unknown"


def is_supported_url(url: str) -> bool:
    """True jika URL berasal dari platform yang didukung."""
    return detect_platform(url) != "unknown"


def download_audio(url: str, dest_dir: Path) -> tuple[Path, str]:
    """Unduh audio dari `url` ke `dest_dir`.

    Returns:
        (path_audio_mentah, judul_lagu)

    Raises:
        ValueError: URL tidak didukung / gagal diunduh.
    """
    platform = detect_platform(url)
    if platform == "unknown":
        raise ValueError("URL tidak didukung. Hanya menerima YouTube & SoundCloud.")

    outtmpl = str(dest_dir / "%(id)s.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": outtmpl,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "restrictfilenames": True,
        "retries": 3,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
    except yt_dlp.utils.DownloadError as exc:
        raise ValueError(f"Gagal mengunduh audio dari URL: {exc}") from exc

    raw_path = Path(filename)
    if not raw_path.exists():
        # Beberapa postprocessor mengubah ekstensi; ambil file terbaru di dest_dir.
        candidates = sorted(
            dest_dir.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True
        )
        candidates = [c for c in candidates if c.is_file()]
        if not candidates:
            raise ValueError("Audio terunduh tetapi berkas tidak ditemukan.")
        raw_path = candidates[0]

    title = (info.get("title") if isinstance(info, dict) else None) or raw_path.stem
    log.info("Audio diunduh dari %s: %s", platform, raw_path.name)
    return raw_path, title
