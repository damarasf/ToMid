"""Analisis metadata musik dari file MIDI menggunakan pretty_midi.

Metrik: durasi, BPM, nada dasar (key), total not.
Estimasi key memakai metode Krumhansl-Schmuckler (korelasi histogram pitch-class).
"""

from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pretty_midi

log = logging.getLogger(__name__)

_KEY_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

# Profil Krumhansl-Schmuckler (mayor & minor).
_MAJOR_PROFILE = np.array(
    [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
)
_MINOR_PROFILE = np.array(
    [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]
)


def _pitch_class_histogram(pm: pretty_midi.PrettyMIDI) -> np.ndarray:
    """Histogram 12 pitch-class, dibobot durasi not (abaikan track drum)."""
    counts = np.zeros(12, dtype=float)
    for inst in pm.instruments:
        if inst.is_drum:
            continue
        for note in inst.notes:
            counts[note.pitch % 12] += max(note.end - note.start, 0.0)
    return counts


def estimate_key(pm: pretty_midi.PrettyMIDI) -> str:
    """Estimasi nada dasar, mis. 'C# minor'. 'Unknown' bila tak cukup data."""
    hist = _pitch_class_histogram(pm)
    if hist.sum() <= 0:
        return "Unknown"

    best_score = -np.inf
    best_key = "Unknown"
    for tonic in range(12):
        for profile, mode in ((_MAJOR_PROFILE, "major"), (_MINOR_PROFILE, "minor")):
            rotated = np.roll(profile, tonic)
            # Korelasi Pearson; aman karena hist & profile tak konstan.
            score = float(np.corrcoef(rotated, hist)[0, 1])
            if score > best_score:
                best_score = score
                best_key = f"{_KEY_NAMES[tonic]} {mode}"
    return best_key


def _estimate_bpm(pm: pretty_midi.PrettyMIDI) -> float:
    """Estimasi tempo; fallback ke tempo change pertama atau 0.0."""
    try:
        return round(float(pm.estimate_tempo()), 2)
    except (ValueError, IndexError):
        _times, tempos = pm.get_tempo_changes()
        return round(float(tempos[0]), 2) if len(tempos) else 0.0


def analyze(midi_path: Path) -> dict:
    """Ekstrak metrik dari file MIDI.

    Returns dict: duration_sec, bpm, key, total_notes.

    Raises:
        ValueError: bila MIDI tak terbaca.
    """
    try:
        pm = pretty_midi.PrettyMIDI(str(midi_path))
    except Exception as exc:  # noqa: BLE001 — pretty_midi melempar beragam error
        raise ValueError(f"Gagal membaca MIDI untuk analisis: {exc}") from exc

    total_notes = sum(len(inst.notes) for inst in pm.instruments)
    return {
        "duration_sec": round(float(pm.get_end_time()), 2),
        "bpm": _estimate_bpm(pm),
        "key": estimate_key(pm),
        "total_notes": int(total_notes),
    }
