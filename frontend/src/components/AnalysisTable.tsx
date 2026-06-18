import type { SongMetadata } from "../types";

interface Props {
  metadata: SongMetadata;
  engineUsed?: string | null;
}

function formatDuration(sec: number): string {
  const m = Math.floor(sec / 60);
  const s = Math.round(sec % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}

/** Tabel ringkasan analisis musik. */
export default function AnalysisTable({ metadata, engineUsed }: Props) {
  const rows: Array<[string, string]> = [
    ["Durasi", `${formatDuration(metadata.duration_sec)} (${metadata.duration_sec.toFixed(1)}s)`],
    ["Tempo (BPM)", metadata.bpm ? metadata.bpm.toFixed(1) : "—"],
    ["Nada Dasar", metadata.key],
    ["Total Notes", metadata.total_notes.toLocaleString("id-ID")],
    ["Sumber", metadata.source],
    ["AI Engine", engineUsed ?? "—"],
  ];

  return (
    <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <div className="border-b border-slate-200 px-5 py-3 font-semibold dark:border-slate-800">
        📊 Analisis Musik
      </div>
      <table className="w-full text-sm">
        <tbody>
          {rows.map(([label, value], i) => (
            <tr
              key={label}
              className={i % 2 === 0 ? "bg-transparent" : "bg-slate-50 dark:bg-slate-800/40"}
            >
              <td className="px-5 py-2.5 text-slate-500">{label}</td>
              <td className="px-5 py-2.5 text-right font-medium">{value}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
