import { useCallback, useEffect, useRef, useState } from "react";
import {
  getJobStatus,
  startTranscribeFile,
  startTranscribeUrl,
} from "../api/client";
import type { RequestState, TranscribeResponse } from "../types";

const POLL_INTERVAL_MS = 1500;
const MAX_POLL_MS = 10 * 60 * 1000; // batas 10 menit

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

/**
 * Hook transkripsi mode async: start job lalu polling progres sampai
 * completed/failed. Menangani state idle/loading(+progress)/success/error.
 */
export function useTranscribe() {
  const [state, setState] = useState<RequestState>({ status: "idle" });
  // Penanda pembatalan (reset/unmount) agar polling berhenti.
  const cancelledRef = useRef(false);

  useEffect(() => {
    return () => {
      cancelledRef.current = true;
    };
  }, []);

  const reset = useCallback(() => {
    cancelledRef.current = true;
    setState({ status: "idle" });
  }, []);

  const pollUntilDone = useCallback(async (jobId: string) => {
    const startedAt = Date.now();
    while (!cancelledRef.current) {
      if (Date.now() - startedAt > MAX_POLL_MS) {
        setState({
          status: "error",
          message: "Waktu proses melebihi batas. Coba file yang lebih pendek.",
        });
        return;
      }
      let job: TranscribeResponse;
      try {
        job = await getJobStatus(jobId);
      } catch (err) {
        setState({ status: "error", message: (err as Error).message });
        return;
      }
      if (cancelledRef.current) return;

      if (job.status === "completed") {
        setState({ status: "success", data: job });
        return;
      }
      if (job.status === "failed") {
        setState({ status: "error", message: job.error || "Transkripsi gagal." });
        return;
      }
      setState({
        status: "loading",
        message: "Memproses audio...",
        stage: job.stage,
        progress: job.progress ?? 0,
      });
      await sleep(POLL_INTERVAL_MS);
    }
  }, []);

  const run = useCallback(
    async (starter: () => Promise<TranscribeResponse>, initialMsg: string) => {
      cancelledRef.current = false;
      setState({ status: "loading", message: initialMsg, progress: 5 });
      try {
        const job = await starter();
        if (cancelledRef.current) return;
        await pollUntilDone(job.job_id);
      } catch (err) {
        setState({ status: "error", message: (err as Error).message });
      }
    },
    [pollUntilDone],
  );

  const runFile = useCallback(
    (file: File) => run(() => startTranscribeFile(file), `Mengunggah "${file.name}"...`),
    [run],
  );

  const runUrl = useCallback(
    (url: string) => run(() => startTranscribeUrl(url), "Mengirim URL ke server..."),
    [run],
  );

  return { state, runFile, runUrl, reset };
}
