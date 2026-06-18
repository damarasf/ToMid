import { useEffect, useState } from "react";
import { checkHealth } from "./api/client";
import AnalysisTable from "./components/AnalysisTable";
import DownloadButton from "./components/DownloadButton";
import InputPanel from "./components/InputPanel";
import MidiPlayer from "./components/MidiPlayer";
import ProgressBar from "./components/ProgressBar";
import ThemeToggle from "./components/ThemeToggle";
import { useTranscribe } from "./hooks/useTranscribe";

export default function App() {
  const { state, runFile, runUrl, reset } = useTranscribe();
  const [backendUp, setBackendUp] = useState<boolean | null>(null);

  const busy = state.status === "loading";

  useEffect(() => {
    checkHealth().then(setBackendUp);
  }, []);

  return (
    <div className="min-h-screen">
      <header className="mx-auto flex max-w-4xl items-center justify-between px-4 py-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">
            🎹 AI Piano-to-MIDI Transcriber
          </h1>
          <p className="text-sm text-slate-500">
            Ubah rekaman piano menjadi MIDI + analisis musik.
          </p>
        </div>
        <ThemeToggle />
      </header>

      <main className="mx-auto flex max-w-4xl flex-col gap-6 px-4 pb-16">
        {backendUp === false && (
          <div className="rounded-xl border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-800 dark:border-amber-700/60 dark:bg-amber-900/20 dark:text-amber-300">
            ⚠️ Backend tidak terdeteksi. Jalankan server FastAPI di port 8000.
          </div>
        )}

        <InputPanel disabled={busy} onSubmitFile={runFile} onSubmitUrl={runUrl} />

        {/* --- State: loading (progress bar real-time) --- */}
        {state.status === "loading" && (
          <ProgressBar
            stage={state.stage}
            progress={state.progress}
            message={state.message}
          />
        )}

        {/* --- State: error --- */}
        {state.status === "error" && (
          <div className="rounded-2xl border border-red-300 bg-red-50 px-5 py-4 text-red-700 dark:border-red-800/60 dark:bg-red-900/20 dark:text-red-300">
            <p className="font-medium">Gagal memproses</p>
            <p className="mt-1 text-sm">{state.message}</p>
            <button
              onClick={reset}
              className="mt-3 rounded-lg border border-red-300 px-3 py-1.5 text-sm hover:bg-red-100 dark:border-red-800 dark:hover:bg-red-900/40"
            >
              Coba lagi
            </button>
          </div>
        )}

        {/* --- State: success --- */}
        {state.status === "success" && state.data.metadata && state.data.midi_base64 && (
          <div className="grid grid-cols-1 gap-6 md:grid-cols-5">
            <section className="flex flex-col gap-4 md:col-span-3">
              <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
                <h2 className="mb-3 font-semibold">🎼 Piano Roll & Preview</h2>
                <MidiPlayer midiBase64={state.data.midi_base64} />
              </div>
              <DownloadButton
                midiBase64={state.data.midi_base64}
                filename={state.data.metadata.filename}
              />
            </section>

            <aside className="md:col-span-2">
              <AnalysisTable
                metadata={state.data.metadata}
                engineUsed={state.data.engine_used}
              />
            </aside>
          </div>
        )}
      </main>

      <footer className="mx-auto max-w-4xl px-4 pb-8 text-center text-xs text-slate-400">
        Backend: FastAPI + ByteDance/Spotify · Frontend: React + Vite + Tailwind ·
        Visualizer: Magenta html-midi-player
      </footer>
    </div>
  );
}
