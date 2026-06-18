"""Engine transkripsi audio → MIDI.

Engine utama : piano-transcription-inference (ByteDance).
Fallback     : basic-pitch (Spotify), dipakai bila engine utama gagal init/inferensi.

Model ByteDance dimuat sekali (lazy singleton) lalu dipakai ulang antar-request.
"""

from __future__ import annotations

import logging
from pathlib import Path

log = logging.getLogger(__name__)

# Singleton model ByteDance agar tidak reload tiap request.
_bytedance_model = None


def _load_bytedance(device: str):
    """Muat (sekali) model PianoTranscription ByteDance."""
    global _bytedance_model
    if _bytedance_model is None:
        from piano_transcription_inference import PianoTranscription

        log.info("Memuat engine utama ByteDance (device=%s)...", device)
        _bytedance_model = PianoTranscription(device=device)
    return _bytedance_model


def _transcribe_bytedance(wav_path: Path, out_midi_path: Path, device: str) -> None:
    from piano_transcription_inference import load_audio, sample_rate

    model = _load_bytedance(device)
    audio, _ = load_audio(str(wav_path), sr=sample_rate, mono=True)
    model.transcribe(audio, str(out_midi_path))


def _transcribe_basic_pitch(wav_path: Path, out_midi_path: Path) -> None:
    from basic_pitch import ICASSP_2022_MODEL_PATH
    from basic_pitch.inference import predict

    _model_output, midi_data, _note_events = predict(
        str(wav_path), ICASSP_2022_MODEL_PATH
    )
    midi_data.write(str(out_midi_path))


def transcribe(wav_path: Path, out_midi_path: Path, device: str = "cpu") -> str:
    """Transkripsi WAV → MIDI. Kembalikan nama engine yang berhasil dipakai.

    Coba ByteDance dulu; jika gagal (init/inferensi), otomatis fallback ke basic-pitch.

    Raises:
        RuntimeError: bila SEMUA engine gagal.
    """
    # --- Engine utama: ByteDance ---
    try:
        _transcribe_bytedance(wav_path, out_midi_path, device)
        log.info("Transkripsi sukses via engine utama (bytedance).")
        return "bytedance"
    except Exception as exc:  # noqa: BLE001 — sengaja luas untuk memicu fallback
        log.warning("Engine utama (ByteDance) gagal: %s. Beralih ke fallback.", exc)

    # --- Fallback: basic-pitch ---
    try:
        _transcribe_basic_pitch(wav_path, out_midi_path)
        log.info("Transkripsi sukses via fallback (basic-pitch).")
        return "basic-pitch"
    except Exception as exc:  # noqa: BLE001
        log.error("Engine fallback (basic-pitch) juga gagal: %s", exc)
        raise RuntimeError(
            f"Semua engine transkripsi gagal memproses audio: {exc}"
        ) from exc


def probe_engine() -> str:
    """Cek engine mana yang tersedia tanpa memuat model (untuk /health)."""
    try:
        import piano_transcription_inference  # noqa: F401

        return "bytedance"
    except Exception:  # noqa: BLE001
        pass
    try:
        import basic_pitch  # noqa: F401

        return "basic-pitch"
    except Exception:  # noqa: BLE001
        return "none"
