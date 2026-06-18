---
description: Setup awal environment backend & frontend (cross-platform)
---

Lakukan setup penuh proyek untuk OS saat ini ($ARGUMENTS jika ada catatan khusus):

1. **Cek prasyarat**: pastikan `python --version` (>=3.9), `node --version` (>=18),
   dan `ffmpeg -version` tersedia. Jika `ffmpeg` tidak ada, beri instruksi instalasi
   sesuai OS (Windows: `winget install Gyan.FFmpeg` · macOS: `brew install ffmpeg`).
2. **Backend**: buat virtualenv di `backend/venv`, aktifkan, lalu
   `pip install -r backend/requirements.txt`.
3. **Frontend**: jalankan `npm install` di `frontend/`.
4. Salin `backend/.env.example` → `backend/.env` jika belum ada.
5. Laporkan hasil tiap langkah; berhenti & tampilkan error jika ada yang gagal.
