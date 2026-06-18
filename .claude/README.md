# .claude/ — Konfigurasi Claude Code

Folder ini berisi otomatisasi & konteks agar pengembangan proyek lebih cepat dan konsisten.

## Isi

### `settings.json`
- **permissions.allow**: pre-approve perintah dev umum (python, pip, uvicorn, npm, ffmpeg, pytest…)
  supaya tidak muncul prompt berulang.
- **permissions.deny**: blokir baca `.env`, `venv/`, `node_modules/`.
- **env**: `PYTHONUTF8=1` & `PYTHONUNBUFFERED=1` — kunci konsistensi output di Windows/macOS.
- **hooks.PostToolUse**: setiap kali file `.py` diedit, jalankan `ruff --fix` + `black` otomatis
  (hanya jika tool tersedia; aman di-skip bila belum terinstal).

### `commands/` — slash commands
| Command | Fungsi |
|---|---|
| `/setup` | Setup environment backend & frontend (cek prasyarat, install deps) |
| `/run-backend` | Jalankan FastAPI dev server (`uvicorn`, port 8000) |
| `/run-frontend` | Jalankan Vite dev server (port 5173) |
| `/test` | Jalankan `pytest` backend |
| `/format` | Format & lint backend (`black` + `ruff`) |

### `skills/` — skill berbasis konvensi
| Skill | Kapan dipakai |
|---|---|
| `add-endpoint` | Saat menambah endpoint FastAPI baru (pola router+schema+service) |
| `audio-pipeline` | Saat mengubah logika pipeline audio→MIDI atau engine AI |

### `agents/` — subagent spesialis
| Agent | Spesialisasi |
|---|---|
| `audio-debugger` | Diagnosa kegagalan pipeline audio/transkripsi |
| `api-tester` | Uji endpoint REST end-to-end |
| `frontend-engineer` | Bangun komponen React/Vite/Tailwind |
| `cross-platform-auditor` | Audit pelanggaran kompatibilitas Windows/macOS |

## Catatan
- Hook auto-format butuh `jq`, `ruff`, dan `black` di PATH. Jika belum ada, hook tidak berefek
  (di-skip diam-diam) dan tidak akan menggagalkan operasi.
