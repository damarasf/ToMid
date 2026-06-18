---
description: Format & lint kode backend (black + ruff)
---

Rapikan dan periksa kualitas kode backend:

1. Dari folder `backend/`, jalankan:
   - `black .` — auto-format
   - `ruff check . --fix` — lint + auto-fix yang aman
2. Laporkan file yang diubah dan sisa peringatan yang butuh perbaikan manual.
3. Jangan mengubah logika; hanya formatting & lint. Jika ruff menyarankan perubahan berisiko,
   tanyakan dulu sebelum menerapkannya.
