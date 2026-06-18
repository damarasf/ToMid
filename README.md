# 🎹 AI Piano-to-MIDI Transcriber

Transkripsi rekaman piano (file audio atau URL YouTube/SoundCloud) menjadi file **MIDI**
+ metadata musik, dengan **Piano Roll interaktif** dan **audio preview** di browser.

Arsitektur **decoupled**: Backend API (FastAPI) terpisah dari Frontend (React + Vite).
Berjalan di **Windows** & **macOS**.

## Dokumentasi
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — struktur, data flow, skema API
- [`docs/INSTALL.md`](docs/INSTALL.md) — instalasi FFmpeg & setup
- [`CLAUDE.md`](CLAUDE.md) — konvensi & aturan pengembangan

## Quick Start (Backend)
```bash
cd backend
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
- API docs: <http://localhost:8000/docs>
- Health: <http://localhost:8000/api/health>

> Pastikan **FFmpeg** terpasang — lihat [`docs/INSTALL.md`](docs/INSTALL.md).

## Stack
**Backend**: FastAPI · piano-transcription-inference (ByteDance) + basic-pitch (Spotify, fallback) ·
yt-dlp · pydub/ffmpeg · pretty_midi
**Frontend** (Phase 2): React + Vite + TypeScript · Tailwind CSS · html-midi-player / Tone.js
