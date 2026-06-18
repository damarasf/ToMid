---
description: Jalankan server backend FastAPI (dev, auto-reload)
---

Jalankan backend FastAPI dalam mode development:

1. Pastikan virtualenv `backend/venv` aktif.
2. Dari folder `backend/`, jalankan:
   `uvicorn app.main:app --reload --port 8000`
3. Konfirmasi server hidup dengan cek `GET http://localhost:8000/api/health`.
4. Tampilkan URL Swagger docs: `http://localhost:8000/docs`.

Jika port 8000 dipakai, sarankan port alternatif lewat `--port`.
