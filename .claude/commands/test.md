---
description: Jalankan test suite backend (pytest)
---

Jalankan pengujian backend:

1. Pastikan virtualenv `backend/venv` aktif.
2. Dari folder `backend/`, jalankan: `pytest -q`.
3. Jika ada argumen ($ARGUMENTS), teruskan ke pytest (mis. path file atau `-k namatest`).
4. Ringkas hasil: jumlah lulus/gagal. Untuk yang gagal, tampilkan nama tes + pesan assert,
   lalu usulkan perbaikan. Jangan ubah tes hanya agar lulus tanpa memahami penyebabnya.
