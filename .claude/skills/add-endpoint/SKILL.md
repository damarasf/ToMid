---
name: add-endpoint
description: Menambahkan endpoint API FastAPI baru mengikuti konvensi proyek (router + schema Pydantic + service). Gunakan saat user minta membuat route/endpoint backend baru.
---

# Menambah Endpoint FastAPI Baru

Ikuti pola modular proyek ini (lihat `docs/ARCHITECTURE.md`). Jangan menumpuk logika di `main.py`.

## Langkah

1. **Schema** (`app/schemas/`): definisikan model Pydantic untuk request & response.
   Jangan kembalikan `dict` mentah — selalu lewat model bertipe.

2. **Service** (`app/services/`): tulis logika bisnis murni di sini (tanpa objek FastAPI).
   Fungsi pakai type hints lengkap. I/O file via `pathlib`/`tempfile`. Kerja blocking/AI
   dijalankan via `run_in_threadpool` atau `BackgroundTasks`.

3. **Router** (`app/routers/`): definisikan path operation. Tugasnya tipis — validasi input,
   panggil service, bentuk response. Daftarkan router di `app/main.py` via `include_router`.

4. **Error handling**: lempar `HTTPException` dengan status tepat (400/404/413/422/500) dan
   `detail` yang actionable. Validasi di boundary (ekstensi, ukuran, format URL).

5. **Dokumentasi**: tambahkan endpoint baru ke tabel "Skema Endpoint API" di
   `docs/ARCHITECTURE.md` agar tetap jadi sumber kebenaran.

6. **Tes**: tambah kasus di `backend/tests/` (TestClient) — jalur sukses + minimal satu jalur error.

## Checklist sebelum selesai
- [ ] Type hints lengkap & response bertipe Pydantic
- [ ] Status code & pesan error benar
- [ ] Cross-platform (tidak ada path/temp hardcoded)
- [ ] Cleanup file sementara terjamin (try/finally / context manager)
- [ ] ARCHITECTURE.md & tes diperbarui
