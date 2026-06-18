"""Pre-processing audio → WAV, 16 kHz, Mono, PCM 16-bit.

Format target ini WAJIB sebelum masuk ke engine AI (lihat audio-pipeline skill).
"""

from __future__ import annotations

import logging
from pathlib import Path

from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError

log = logging.getLogger(__name__)

TARGET_SAMPLE_RATE = 16_000
TARGET_CHANNELS = 1
TARGET_SAMPLE_WIDTH = 2  # 16-bit PCM


def to_wav_16k_mono(src: Path, dest_dir: Path) -> Path:
    """Konversi file audio apa pun ke WAV 16 kHz mono.

    Raises:
        ValueError: bila audio korup / tidak dapat didecode.
    """
    try:
        audio = AudioSegment.from_file(src)
    except CouldntDecodeError as exc:
        raise ValueError(
            "Audio korup atau format tidak dikenali. Pastikan file valid (.mp3/.wav)."
        ) from exc
    except FileNotFoundError as exc:
        raise ValueError(f"Berkas audio tidak ditemukan: {src}") from exc

    if len(audio) == 0:
        raise ValueError("Audio kosong (durasi 0).")

    audio = (
        audio.set_frame_rate(TARGET_SAMPLE_RATE)
        .set_channels(TARGET_CHANNELS)
        .set_sample_width(TARGET_SAMPLE_WIDTH)
    )

    out_path = dest_dir / f"{src.stem}_16k_mono.wav"
    audio.export(out_path, format="wav")

    log.info(
        "Pre-process selesai: %s (%d Hz, %d ch)",
        out_path.name,
        TARGET_SAMPLE_RATE,
        TARGET_CHANNELS,
    )
    return out_path
