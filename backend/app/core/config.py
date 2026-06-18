"""Konfigurasi aplikasi backend (pydantic-settings).

Semua nilai dapat dioverride lewat file `.env` atau environment variable.
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Batas ukuran upload dalam MB.
    max_upload_mb: int = 50

    # Daftar origin frontend yang diizinkan (CORS), dipisah koma.
    allowed_origins: str = "http://localhost:5173,http://localhost:3000"

    # Device inferensi AI: "cpu" atau "cuda".
    ai_device: str = "cpu"

    # Masa simpan file MIDI hasil (detik) sebelum disapu otomatis.
    job_ttl_sec: int = 1800

    @property
    def origins_list(self) -> list[str]:
        """Pecah `allowed_origins` menjadi list bersih."""
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024


settings = Settings()
