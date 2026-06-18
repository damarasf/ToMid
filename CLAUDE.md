# CLAUDE.md — AI Piano-to-MIDI Transcriber

> Panduan instruksi (Custom Instructions) untuk Claude Code saat bekerja di repo ini.
> Baca file ini lebih dulu sebelum menulis/mengubah kode apa pun.

---

## 1. Ringkasan Proyek

Aplikasi **production-ready** yang mentranskripsikan rekaman piano (file audio atau URL
YouTube/SoundCloud) menjadi file **MIDI** + metadata musik, lalu menampilkannya di web
dengan **Piano Roll interaktif** dan **audio preview**.

Arsitektur: **Decoupled** — Backend API (FastAPI) terpisah penuh dari Frontend (React+Vite).
Keduanya WAJIB berjalan sempurna di **Windows** dan **macOS**.

---

## 2. Arsitektur Teknologi

### Backend (`/backend`)
| Komponen | Teknologi | Catatan |
|---|---|---|
| API Framework | **FastAPI** + Uvicorn | REST, async, OpenAPI auto-docs di `/docs` |
| AI Inference (utama) | **`piano-transcription-inference`** (ByteDance) | Mesin transkripsi utama |
| AI Inference (fallback) | **`basic-pitch`** (Spotify) | Dipakai jika library utama gagal init |
| Downloader | **`yt-dlp`** | Deteksi pintar URL YouTube & SoundCloud |
| Audio Pre-process | **`ffmpeg-python`** + **`pydub`** | Output target: **WAV, 16 kHz, Mono** |
| Music Analyzer | **`pretty_midi`** | Durasi, BPM, Nada Dasar (Key), Total Notes |
| File Mgmt | **`pathlib`** + **`tempfile`** | WAJIB — jangan pakai string path manual |

### Frontend (`/frontend`)
| Komponen | Teknologi |
|---|---|
| Framework | **React.js** + **Vite** (TypeScript) |
| Styling | **Tailwind CSS** (responsif, dark/light mode) |
| Player & Visualizer | **`<html-midi-player>`** (Magenta) / **`Tone.js`** |
| HTTP Client | `fetch` / `axios` |

---

## 3. Konvensi Penulisan Kode

### Umum
- **Bahasa komentar & dokumentasi**: Bahasa Indonesia ringkas; nama simbol dalam Bahasa Inggris.
- Tulis kode yang **menyatu** dengan gaya file di sekitarnya (idiom, density komentar, naming).
- Jangan over-engineer. Tambahkan abstraksi hanya saat benar-benar dibutuhkan.

### Python (Backend)
- **Style**: PEP 8, format dengan **`black`**, lint dengan **`ruff`**.
- **Naming**: `snake_case` untuk fungsi/variabel, `PascalCase` untuk class, `UPPER_SNAKE` untuk konstanta.
- **Type hints WAJIB** di semua signature fungsi publik.
- **Pydantic models** untuk semua request/response schema (jangan dict mentah).
- Fungsi async untuk I/O; offload kerja AI yang CPU/GPU-bound ke thread/worker
  (`run_in_threadpool` / `BackgroundTasks`) supaya event loop tidak ke-block.
- Struktur modular: `routers/`, `services/`, `core/`, `schemas/` — jangan menumpuk di `main.py`.

### TypeScript/React (Frontend)
- **Naming**: Komponen `PascalCase.tsx`, hook `useCamelCase.ts`, util `camelCase.ts`.
- Function components + hooks saja (no class components).
- Tailwind utility-first; hindari CSS file terpisah kecuali untuk global/reset.
- State API call: tangani **loading / success / error** secara eksplisit.

---

## 4. Error Handling (STRICT)

- **Jangan pernah** menelan exception diam-diam (`except: pass` dilarang).
- Backend: lempar **`HTTPException`** dengan status code yang benar + pesan jelas.
  - `400` URL/format tidak valid · `422` audio korup/tak terbaca · `500` kegagalan internal/AI.
- Validasi input di **batas** (boundary): ekstensi file, ukuran, format URL → tolak lebih awal.
- Setiap error yang dikembalikan ke user harus **actionable** (beri tahu apa yang salah & cara perbaiki).
- Log error lengkap di server (stack trace), tapi **jangan bocorkan** detail internal ke klien.
- AI engine: jika `piano-transcription-inference` gagal init → **fallback otomatis** ke `basic-pitch`,
  catat di log engine mana yang dipakai, kembalikan info ini di metadata respons.

---

## 5. Aturan Cross-Platform (STRICT)

Aplikasi WAJIB identik perilakunya di Windows & macOS.

- **DILARANG** hardcode separator path (`/` atau `\`). Selalu `pathlib.Path`.
- **DILARANG** hardcode direktori temp (`/tmp`, `C:\Temp`). Selalu `tempfile.gettempdir()`
  atau `tempfile.NamedTemporaryFile` / `TemporaryDirectory`.
- Buka file teks dengan `encoding="utf-8"` eksplisit.
- Cari binary eksternal (`ffmpeg`) lewat PATH; beri pesan instalasi jelas jika tidak ada.
- Jangan asumsikan shell command spesifik OS di kode runtime.

---

## 6. Cleanup Layer (WAJIB)

- Setiap file mentah (MP3/WAV unduhan & hasil pre-process) **dihapus otomatis** setelah MIDI jadi.
- Gunakan `tempfile.TemporaryDirectory()` (context manager) atau blok `try/finally`
  agar cleanup tetap jalan walau terjadi error di tengah proses.
- Tidak boleh ada file audio mentah yang tertinggal di storage server (cegah kebocoran storage).
- File MIDI hasil disimpan sementara hanya selama dibutuhkan untuk respons/download, lalu dibersihkan.

---

## 7. Workflow Pipeline

```
Input (Upload / URL)
  → Validasi & (jika URL) download via yt-dlp
  → Pre-process: ffmpeg/pydub → WAV 16kHz Mono
  → AI Transcription (ByteDance → fallback Spotify)
  → Analisis metadata (pretty_midi)
  → Cleanup file mentah
  → Respons: file .mid + JSON metadata
```

---

## 8. Perintah Pengembangan

```bash
# Backend
cd backend
python -m venv venv && source venv/bin/activate   # Win: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev        # Vite dev server (default :5173)
```

---

## 9. Aturan untuk Claude saat Bekerja di Repo Ini

- Ikuti pembagian **fase** yang diminta user; jangan loncat fase tanpa instruksi.
- Sebelum mengubah file, baca dulu file terkait & ARCHITECTURE.md.
- Jaga konsistensi struktur folder di `docs/ARCHITECTURE.md`.
- Saat menambah dependency, update `requirements.txt` / `package.json` sekaligus.
- Saat menyentuh logika AI/audio, selalu pertahankan fallback & cleanup.
