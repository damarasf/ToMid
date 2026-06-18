# ARCHITECTURE.md — AI Piano-to-MIDI Transcriber

Dokumentasi teknis arsitektur sistem. Sumber kebenaran untuk struktur folder,
alur data, dan kontrak API.

---

## 1. Gambaran Umum

Sistem **Decoupled** dua layanan independen:

```
┌──────────────────────┐        HTTP/REST (JSON + file)       ┌──────────────────────┐
│   FRONTEND (Vite)     │  ───────────────────────────────▶   │   BACKEND (FastAPI)   │
│   React + Tailwind    │  ◀───────────────────────────────   │   Python + AI Engine  │
│   :5173               │      .mid (binary) + metadata        │   :8000               │
└──────────────────────┘                                       └──────────────────────┘
```

- Frontend murni klien; tidak ada logika AI di browser.
- Backend stateless terhadap user; file sementara dibuat & dihapus per-request.
- CORS diaktifkan di backend untuk origin frontend.

---

## 2. Struktur Folder (Directory Tree)

```
ToMid/
├── CLAUDE.md                  # Instruksi untuk Claude Code
├── README.md
├── .gitignore
├── docs/
│   └── ARCHITECTURE.md        # File ini
│
├── .claude/                   # Konfigurasi & otomatisasi Claude Code
│   ├── README.md              # Penjelasan isi folder .claude
│   ├── settings.json          # Permissions, env, hooks auto-format Python
│   ├── commands/              # Custom slash commands (dev workflow)
│   │   ├── setup.md           # /setup        — setup env backend & frontend
│   │   ├── run-backend.md     # /run-backend  — start FastAPI dev server
│   │   ├── run-frontend.md    # /run-frontend — start Vite dev server
│   │   ├── test.md            # /test         — pytest backend
│   │   └── format.md          # /format       — black + ruff
│   ├── skills/                # Skill berbasis konvensi proyek
│   │   ├── add-endpoint/SKILL.md    # Pola menambah endpoint FastAPI baru
│   │   └── audio-pipeline/SKILL.md  # Konvensi pipeline audio→MIDI
│   └── agents/                # Subagent spesialis
│       ├── audio-debugger.md         # Debug pipeline audio/AI
│       ├── api-tester.md             # Uji endpoint FastAPI end-to-end
│       ├── frontend-engineer.md      # React/Vite/Tailwind specialist
│       └── cross-platform-auditor.md # Audit kompatibilitas Win/macOS
│
├── backend/
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # Entry FastAPI: app, CORS, include routers
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py      # Settings (pydantic-settings), path dasar
│   │   │   └── paths.py       # Helper pathlib/tempfile cross-platform
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── transcription.py   # Pydantic: request/response models
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── transcribe.py  # POST /api/transcribe, GET /api/jobs/{id}
│   │   │   └── health.py      # GET /api/health
│   │   └── services/
│   │       ├── __init__.py
│   │       ├── downloader.py  # yt-dlp: deteksi & unduh YouTube/SoundCloud
│   │       ├── preprocess.py  # ffmpeg/pydub → WAV 16kHz Mono
│   │       ├── transcriber.py # Engine ByteDance + fallback basic-pitch
│   │       ├── analyzer.py    # pretty_midi → metadata
│   │       └── jobs.py        # Manajemen job async + cleanup
│   └── tests/
│       └── test_pipeline.py
│
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.ts
    ├── tailwind.config.js
    ├── postcss.config.js
    ├── tsconfig.json
    └── src/
        ├── main.tsx
        ├── App.tsx
        ├── index.css          # Tailwind directives
        ├── api/
        │   └── client.ts      # Wrapper fetch ke backend
        ├── types/
        │   └── index.ts       # Tipe metadata & respons API
        ├── hooks/
        │   └── useTranscribe.ts
        └── components/
            ├── InputPanel.tsx      # Upload file + paste URL
            ├── MidiPlayer.tsx      # <html-midi-player> / Tone.js
            ├── PianoRoll.tsx       # Visualizer piano roll
            ├── AnalysisTable.tsx   # Tabel metadata lagu
            ├── DownloadButton.tsx
            └── ThemeToggle.tsx     # Dark/Light mode
```

---

## 3. Data Flow (Alur Data End-to-End)

```
[1] USER INPUT (Frontend)
      ├─ Mode A: Upload .mp3/.wav  → multipart/form-data
      └─ Mode B: Paste URL         → JSON { "url": "..." }
                          │
                          ▼
[2] POST /api/transcribe  (Backend, FastAPI)
      ├─ Validasi ekstensi/ukuran (upload) atau format URL (paste)
      ├─ Buat job_id + TemporaryDirectory()
      └─ Jalankan pipeline (BackgroundTasks / run_in_threadpool)
                          │
                          ▼
[3] ACQUIRE AUDIO  (services/downloader.py | upload langsung)
      └─ URL → yt-dlp deteksi platform → unduh audio mentah ke temp dir
                          │
                          ▼
[4] PRE-PROCESS  (services/preprocess.py)
      └─ ffmpeg/pydub → konversi ke WAV, 16 kHz, Mono
                          │
                          ▼
[5] AI TRANSCRIPTION  (services/transcriber.py)
      ├─ Coba piano-transcription-inference (ByteDance)
      └─ Jika gagal init → fallback basic-pitch (Spotify)
      → hasil: file .mid di temp dir
                          │
                          ▼
[6] ANALYZE  (services/analyzer.py)
      └─ pretty_midi → { duration, bpm, key, total_notes, ... }
                          │
                          ▼
[7] CLEANUP  (services/jobs.py, try/finally)
      └─ Hapus semua audio mentah + WAV sementara
                          │
                          ▼
[8] RESPONSE → Frontend
      └─ MIDI (base64/URL download) + JSON metadata + engine_used
                          │
                          ▼
[9] RENDER (Frontend)
      ├─ PianoRoll + MidiPlayer (visualisasi + preview audio)
      ├─ AnalysisTable (metadata)
      └─ DownloadButton (.mid)
```

---

## 4. Skema Endpoint API

Base URL: `http://localhost:8000`

### `GET /api/health`
Health check.
```json
{ "status": "ok", "engine": "bytedance", "ffmpeg": true }
```

### `POST /api/transcribe`
Endpoint utama. Mendukung dua mode input.

**Mode A — Upload file** (`multipart/form-data`)
```
file: <binary audio: .mp3 .wav .flac .m4a .ogg .aac>
```

**Mode B — URL** (`multipart/form-data`, field `url`)
```
url: https://www.youtube.com/watch?v=...
```
> Catatan: kedua mode dikirim sebagai `multipart/form-data` (field `file` ATAU `url`),
> bukan JSON terpisah — agar satu endpoint dapat menerima keduanya tanpa konflik parsing.
> Tambahkan query `?async_mode=true` untuk memproses di background + polling job.

**Response (sinkron, 200)** — untuk pipeline cepat:
```json
{
  "job_id": "a1b2c3",
  "status": "completed",
  "engine_used": "bytedance",
  "metadata": {
    "filename": "song.mid",
    "duration_sec": 184.5,
    "bpm": 92.0,
    "key": "C# minor",
    "total_notes": 1432,
    "source": "youtube"
  },
  "midi_base64": "TVRoZAAAAAY...",
  "download_url": "/api/jobs/a1b2c3/download"
}
```

**Response (async, 202)** — untuk pipeline panjang (pakai polling):
```json
{ "job_id": "a1b2c3", "status": "processing" }
```

### `GET /api/jobs/{job_id}`
Polling status job async. Menyertakan `stage` & `progress` (0-100) untuk progress bar.
```json
{
  "job_id": "a1b2c3",
  "status": "processing",
  "stage": "transcribing",
  "progress": 60,
  "metadata": null,
  "error": null
}
```
Tahap (`stage`): `queued` → `downloading` (URL saja) → `preprocessing` → `transcribing`
→ `analyzing` → `completed` (atau `failed`).

### `GET /api/jobs/{job_id}/download`
Unduh file `.mid` (response `Content-Type: audio/midi`, `Content-Disposition: attachment`).

### Format Error (semua endpoint)
```json
{ "detail": "Pesan error yang actionable untuk user." }
```
| Status | Makna |
|---|---|
| 400 | URL/format input tidak valid |
| 413 | File terlalu besar |
| 422 | Audio korup / tidak bisa diproses |
| 404 | job_id tidak ditemukan |
| 500 | Kegagalan internal / AI engine |

---

## 5. Strategi Async & Job

- Pipeline ringan/cepat → respons **sinkron** (200) langsung kirim MIDI+metadata.
- Pipeline berat (lagu panjang/URL) → **202 + job_id**, kerja di `BackgroundTasks`,
  frontend polling `GET /api/jobs/{id}`.
- Kerja AI yang blocking dijalankan via `run_in_threadpool` agar event loop tidak ke-block.
- Store job in-memory (dict) untuk MVP; siapkan abstraksi agar mudah ganti ke Redis nanti.

---

## 6. Konfigurasi Lintas Layanan

- **CORS**: backend mengizinkan origin `http://localhost:5173`.
- **Frontend env**: `VITE_API_BASE_URL=http://localhost:8000`.
- **Backend env** (`.env`): `MAX_UPLOAD_MB`, `ALLOWED_ORIGINS`, `AI_DEVICE` (cpu/cuda).
