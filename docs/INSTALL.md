# INSTALL.md — Panduan Instalasi Sistem

Backend butuh **Python ≥ 3.9** (disarankan 3.10/3.11) dan **FFmpeg** terpasang di sistem
(dipakai oleh `pydub`, `yt-dlp`, dan `librosa` untuk decoding audio).

> Verifikasi cepat: `python --version`, `ffmpeg -version`, `node --version` (≥18 untuk frontend).

---

## 1. Install FFmpeg

### Windows

**Opsi A — winget (direkomendasikan, Windows 10/11):**
```powershell
winget install --id=Gyan.FFmpeg -e
```
Tutup & buka ulang terminal, lalu uji: `ffmpeg -version`.

**Opsi B — Chocolatey:**
```powershell
choco install ffmpeg -y
```

**Opsi C — Manual:**
1. Unduh build dari <https://www.gyan.dev/ffmpeg/builds/> (pilih `ffmpeg-release-full`).
2. Ekstrak ke `C:\ffmpeg`.
3. Tambahkan `C:\ffmpeg\bin` ke **Environment Variables → Path**.
4. Buka terminal baru, uji `ffmpeg -version`.

### macOS

**Homebrew (direkomendasikan):**
```bash
brew install ffmpeg
```
Jika belum punya Homebrew:
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
Uji: `ffmpeg -version`.

---

## 2. Setup Backend (Python)

```bash
cd backend

# Buat & aktifkan virtual environment
python -m venv venv
# Windows (PowerShell):
venv\Scripts\Activate.ps1
# Windows (cmd):
venv\Scripts\activate.bat
# macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

> **Catatan PyTorch**: `torch` di `requirements.txt` adalah build CPU default. Untuk akselerasi
> GPU (CUDA), install torch sesuai instruksi resmi <https://pytorch.org/get-started/locally/>
> lalu set `AI_DEVICE=cuda` di `.env`.

> **Catatan model**: saat transkripsi pertama, `piano-transcription-inference` akan mengunduh
> checkpoint model (~170 MB) secara otomatis. Pastikan ada koneksi internet di run pertama.

### Konfigurasi environment
```bash
# Salin contoh env, lalu sesuaikan bila perlu
cp .env.example .env      # Windows: copy .env.example .env
```

### Jalankan server
```bash
uvicorn app.main:app --reload --port 8000
```
- API: <http://localhost:8000>
- Swagger docs: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/api/health>

---

## 3. Troubleshooting

| Gejala | Penyebab & Solusi |
|---|---|
| `ffmpeg not found` / audio gagal didecode | FFmpeg belum di PATH. Ulangi langkah 1 & buka terminal baru. |
| `RuntimeError: ... torch` saat init engine utama | Normal — sistem otomatis fallback ke `basic-pitch`. Cek log `engine_used`. |
| Download model lambat di run pertama | Wajar (checkpoint ~170 MB). Hanya sekali. |
| `yt-dlp` gagal / HTTP 403 | Update: `pip install -U yt-dlp`. Beberapa URL butuh versi terbaru. |
| Numpy/torch konflik versi | Pastikan `numpy<2.0` (sudah dipin di requirements). |
