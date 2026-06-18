"""Tes ringan untuk logika inti (tanpa memuat model AI berat).

Jalankan: `pytest -q` dari folder backend/.
"""

from __future__ import annotations

import pretty_midi
import pytest

from app.core.paths import safe_filename
from app.services import downloader


# --- Deteksi platform URL ---
@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://www.youtube.com/watch?v=abc123", "youtube"),
        ("https://youtu.be/abc123", "youtube"),
        ("https://soundcloud.com/artist/track", "soundcloud"),
        ("https://example.com/song.mp3", "unknown"),
        ("", "unknown"),
    ],
)
def test_detect_platform(url, expected):
    assert downloader.detect_platform(url) == expected


def test_is_supported_url():
    assert downloader.is_supported_url("https://youtu.be/x")
    assert not downloader.is_supported_url("https://vimeo.com/123")


# --- Sanitasi nama file lintas-platform ---
@pytest.mark.parametrize(
    "raw,expected",
    [
        ("My Song.mp3", "My_Song"),
        ('bad:/\\name?*.wav', "bad_name"),
        ("   ", "transcription"),  # fallback
    ],
)
def test_safe_filename(raw, expected):
    assert safe_filename(raw) == expected


# --- Analyzer: estimasi key & metrik dari MIDI sintetis ---
def _build_c_major_midi(tmp_path):
    pm = pretty_midi.PrettyMIDI()
    inst = pretty_midi.Instrument(program=0)
    # Tangga nada C mayor (C D E F G A B) sebagai not panjang.
    for i, pitch in enumerate([60, 62, 64, 65, 67, 69, 71]):
        inst.notes.append(
            pretty_midi.Note(velocity=100, pitch=pitch, start=i * 0.5, end=i * 0.5 + 0.5)
        )
    pm.instruments.append(inst)
    path = tmp_path / "c_major.mid"
    pm.write(str(path))
    return path


def test_analyze_metrics(tmp_path):
    from app.services.analyzer import analyze

    midi_path = _build_c_major_midi(tmp_path)
    result = analyze(midi_path)

    assert result["total_notes"] == 7
    assert result["duration_sec"] > 0
    assert "major" in result["key"] or "minor" in result["key"]


def test_analyze_invalid_midi(tmp_path):
    from app.services.analyzer import analyze

    bad = tmp_path / "broken.mid"
    bad.write_bytes(b"not a real midi file")
    with pytest.raises(ValueError):
        analyze(bad)


# --- Endpoint health & validasi error (tanpa model) ---
def test_health_and_validation():
    from fastapi.testclient import TestClient

    from app.main import app

    client = TestClient(app)

    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    # Tanpa file & tanpa url -> 400
    r = client.post("/api/transcribe")
    assert r.status_code == 400

    # URL tidak didukung -> 400
    r = client.post("/api/transcribe", data={"url": "https://vimeo.com/123"})
    assert r.status_code == 400

    # Job tidak dikenal -> 404
    r = client.get("/api/jobs/doesnotexist")
    assert r.status_code == 404
