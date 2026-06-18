import { useRef, useState } from "react";

interface Props {
  disabled: boolean;
  onSubmitFile: (file: File) => void;
  onSubmitUrl: (url: string) => void;
}

type Tab = "upload" | "url";

const ACCEPTED = [".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aac"];

/** Panel input: dua mode — Upload File & Paste URL. */
export default function InputPanel({ disabled, onSubmitFile, onSubmitUrl }: Props) {
  const [tab, setTab] = useState<Tab>("upload");
  const [url, setUrl] = useState("");
  const [dragOver, setDragOver] = useState(false);
  const [localError, setLocalError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const validateFile = (file: File): boolean => {
    const ext = "." + (file.name.split(".").pop() || "").toLowerCase();
    if (!ACCEPTED.includes(ext)) {
      setLocalError(`Format tidak didukung. Gunakan ${ACCEPTED.join(" / ")}.`);
      return false;
    }
    setLocalError(null);
    return true;
  };

  const handleFile = (file: File | undefined) => {
    if (!file) return;
    if (validateFile(file)) onSubmitFile(file);
  };

  const handleUrlSubmit = () => {
    const trimmed = url.trim();
    if (!trimmed) {
      setLocalError("Masukkan URL terlebih dahulu.");
      return;
    }
    if (!/^https?:\/\//i.test(trimmed)) {
      setLocalError("URL harus diawali http:// atau https://");
      return;
    }
    setLocalError(null);
    onSubmitUrl(trimmed);
  };

  const tabClass = (active: boolean) =>
    `flex-1 rounded-lg px-4 py-2 text-sm font-medium transition ${
      active
        ? "bg-brand-600 text-white shadow"
        : "text-slate-600 hover:bg-slate-200 dark:text-slate-300 dark:hover:bg-slate-800"
    }`;

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <div className="mb-4 flex gap-2 rounded-xl bg-slate-100 p-1 dark:bg-slate-800/60">
        <button className={tabClass(tab === "upload")} onClick={() => setTab("upload")}>
          📁 Upload File
        </button>
        <button className={tabClass(tab === "url")} onClick={() => setTab("url")}>
          🔗 Paste URL
        </button>
      </div>

      {tab === "upload" ? (
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragOver(true);
          }}
          onDragLeave={() => setDragOver(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDragOver(false);
            handleFile(e.dataTransfer.files?.[0]);
          }}
          onClick={() => fileInputRef.current?.click()}
          className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed p-10 text-center transition ${
            dragOver
              ? "border-brand-500 bg-brand-50 dark:bg-brand-600/10"
              : "border-slate-300 hover:border-brand-500 dark:border-slate-700"
          } ${disabled ? "pointer-events-none opacity-50" : ""}`}
        >
          <span className="text-3xl">🎵</span>
          <p className="mt-2 font-medium">Klik atau seret berkas audio ke sini</p>
          <p className="text-sm text-slate-500">Mendukung MP3, WAV, FLAC, M4A, OGG, AAC</p>
          <input
            ref={fileInputRef}
            type="file"
            accept={ACCEPTED.join(",")}
            className="hidden"
            disabled={disabled}
            onChange={(e) => handleFile(e.target.files?.[0])}
          />
        </div>
      ) : (
        <div className="flex flex-col gap-3">
          <input
            type="url"
            value={url}
            disabled={disabled}
            placeholder="https://www.youtube.com/watch?v=... atau soundcloud.com/..."
            onChange={(e) => setUrl(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && !disabled && handleUrlSubmit()}
            className="w-full rounded-xl border border-slate-300 bg-transparent px-4 py-3 outline-none focus:border-brand-500 dark:border-slate-700"
          />
          <button
            onClick={handleUrlSubmit}
            disabled={disabled}
            className="rounded-xl bg-brand-600 px-4 py-3 font-medium text-white transition hover:bg-brand-700 disabled:opacity-50"
          >
            Transkripsi dari URL
          </button>
          <p className="text-xs text-slate-500">
            Deteksi otomatis: YouTube & SoundCloud.
          </p>
        </div>
      )}

      {localError && (
        <p className="mt-3 text-sm text-red-500" role="alert">
          {localError}
        </p>
      )}
    </div>
  );
}
