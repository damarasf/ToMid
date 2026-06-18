interface Props {
  stage?: string | null;
  progress: number;
  message: string;
}

// Label tahap pipeline yang ramah pengguna (selaras dengan backend jobs.py).
const STAGE_LABELS: Record<string, string> = {
  queued: "Menyiapkan…",
  downloading: "Mengunduh audio dari URL…",
  preprocessing: "Konversi audio (WAV 16 kHz mono)…",
  transcribing: "AI mentranskripsi nada piano…",
  analyzing: "Menganalisis metadata musik…",
  completed: "Selesai",
  failed: "Gagal",
};

/** Bar progres dengan label tahap untuk mode async. */
export default function ProgressBar({ stage, progress, message }: Props) {
  const label = (stage && STAGE_LABELS[stage]) || message;
  const pct = Math.max(0, Math.min(100, progress));

  return (
    <div className="rounded-2xl border border-slate-200 bg-white px-5 py-4 dark:border-slate-800 dark:bg-slate-900">
      <div className="mb-2 flex items-center justify-between text-sm">
        <span className="flex items-center gap-2 font-medium">
          <span className="h-4 w-4 animate-spin rounded-full border-2 border-brand-500 border-t-transparent" />
          {label}
        </span>
        <span className="tabular-nums text-slate-500">{pct}%</span>
      </div>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
        <div
          className="h-full rounded-full bg-brand-600 transition-all duration-500 ease-out"
          style={{ width: `${pct}%` }}
          role="progressbar"
          aria-valuenow={pct}
          aria-valuemin={0}
          aria-valuemax={100}
        />
      </div>
    </div>
  );
}
