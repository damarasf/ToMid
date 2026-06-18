// Wrapper panggilan ke backend FastAPI.
import type { TranscribeResponse } from "../types";

const BASE_URL =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") ||
  "http://localhost:8000";

/** Ekstrak pesan error backend (field `detail`) dari respons non-2xx. */
async function parseError(res: Response): Promise<string> {
  try {
    const body = await res.json();
    if (typeof body?.detail === "string") return body.detail;
    if (Array.isArray(body?.detail)) return body.detail.map((d: any) => d.msg).join(", ");
  } catch {
    /* abaikan parse error */
  }
  return `Permintaan gagal (HTTP ${res.status}).`;
}

async function postTranscribe(form: FormData): Promise<TranscribeResponse> {
  let res: Response;
  try {
    // Mode async: backend langsung balas job_id, proses jalan di background.
    res = await fetch(`${BASE_URL}/api/transcribe?async_mode=true`, {
      method: "POST",
      body: form,
    });
  } catch {
    throw new Error(
      "Tidak dapat terhubung ke server. Pastikan backend berjalan di " + BASE_URL,
    );
  }
  if (!res.ok) {
    throw new Error(await parseError(res));
  }
  return (await res.json()) as TranscribeResponse;
}

/** Mulai transkripsi dari berkas (async) — kembalikan job awal. */
export function startTranscribeFile(file: File): Promise<TranscribeResponse> {
  const form = new FormData();
  form.append("file", file);
  return postTranscribe(form);
}

/** Mulai transkripsi dari URL (async) — kembalikan job awal. */
export function startTranscribeUrl(url: string): Promise<TranscribeResponse> {
  const form = new FormData();
  form.append("url", url);
  return postTranscribe(form);
}

/** Ambil status job untuk polling progres. */
export async function getJobStatus(jobId: string): Promise<TranscribeResponse> {
  let res: Response;
  try {
    res = await fetch(`${BASE_URL}/api/jobs/${jobId}`);
  } catch {
    throw new Error("Koneksi ke server terputus saat memantau progres.");
  }
  if (!res.ok) {
    throw new Error(await parseError(res));
  }
  return (await res.json()) as TranscribeResponse;
}

/** Cek kesehatan backend. */
export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${BASE_URL}/api/health`);
    return res.ok;
  } catch {
    return false;
  }
}
