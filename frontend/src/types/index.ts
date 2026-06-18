// Tipe yang selaras dengan skema backend (docs/ARCHITECTURE.md).

export type JobStatus = "processing" | "completed" | "failed";

export interface SongMetadata {
  filename: string;
  duration_sec: number;
  bpm: number;
  key: string;
  total_notes: number;
  source: string;
}

export interface TranscribeResponse {
  job_id: string;
  status: JobStatus;
  stage?: string | null;
  progress?: number;
  engine_used?: string | null;
  metadata?: SongMetadata | null;
  midi_base64?: string | null;
  download_url?: string | null;
  error?: string | null;
}

export type RequestState =
  | { status: "idle" }
  | { status: "loading"; message: string; stage?: string | null; progress: number }
  | { status: "success"; data: TranscribeResponse }
  | { status: "error"; message: string };
