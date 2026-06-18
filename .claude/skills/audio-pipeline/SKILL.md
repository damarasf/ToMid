---
name: audio-pipeline
description: Panduan & konvensi untuk bekerja pada pipeline audio→MIDI (download, preprocess, transkripsi AI, analisis, cleanup). Gunakan saat menambah/mengubah logika pemrosesan audio atau engine AI.
---

# Konvensi Pipeline Audio → MIDI

Urutan tahap (lihat data flow di `docs/ARCHITECTURE.md`):
`acquire → preprocess → transcribe → analyze → cleanup`

## Aturan per Tahap

### 1. Acquire (`services/downloader.py`)
- Deteksi platform dari URL (YouTube / SoundCloud) sebelum mengunduh.
- Pakai `yt-dlp` dengan `outtmpl` di dalam temp dir milik job.
- Tolak URL tak dikenal/invalid dengan error 400 yang jelas.

### 2. Preprocess (`services/preprocess.py`)
- Target WAJIB: **WAV, 16 kHz, Mono, PCM**. Tidak ada pengecualian.
- Gunakan `ffmpeg-python`/`pydub`. Verifikasi hasil (sample rate & channel) sebelum lanjut.
- File korup / tak terbaca → error 422.

### 3. Transcribe (`services/transcriber.py`)
- **Engine utama**: `piano-transcription-inference` (ByteDance).
- **Fallback**: jika init/inferensi engine utama gagal → otomatis pakai `basic-pitch` (Spotify).
- Catat di log engine mana yang dipakai; kembalikan `engine_used` di metadata respons.
- Inferensi itu blocking → jalankan via `run_in_threadpool`.

### 4. Analyze (`services/analyzer.py`)
- Pakai `pretty_midi`: `duration_sec`, `bpm`, `key` (nada dasar), `total_notes`.

### 5. Cleanup (`services/jobs.py`)
- Hapus SEMUA file mentah & WAV sementara setelah MIDI jadi.
- Gunakan `TemporaryDirectory()` atau `try/finally` agar cleanup jalan walau ada error.
- Tidak boleh ada file audio tertinggal (cegah leak storage).

## Aturan Lintas-Platform (wajib)
- Semua path via `pathlib.Path`; temp via `tempfile`. Tidak ada literal `/tmp` atau `C:\`.
- `ffmpeg` dicari lewat PATH; jika tidak ada, beri pesan instalasi sesuai OS.

## Checklist
- [ ] Output WAV terverifikasi 16 kHz / mono
- [ ] Fallback engine berfungsi & `engine_used` terlaporkan
- [ ] Inferensi tidak memblokir event loop
- [ ] Cleanup terjamin via context manager / finally
- [ ] Bebas path/temp hardcoded
