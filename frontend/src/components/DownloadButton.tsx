interface Props {
  midiBase64: string;
  filename: string;
}

/** Tombol unduh file .mid (dibangun dari base64 → Blob, tanpa request ulang). */
export default function DownloadButton({ midiBase64, filename }: Props) {
  const handleDownload = () => {
    // Decode base64 → byte array → Blob.
    const binary = atob(midiBase64);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
    const blob = new Blob([bytes], { type: "audio/midi" });

    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename.endsWith(".mid") ? filename : `${filename}.mid`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  };

  return (
    <button
      onClick={handleDownload}
      className="flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-600 px-4 py-3 font-semibold text-white transition hover:bg-emerald-700"
    >
      ⬇️ Download MIDI (.mid)
    </button>
  );
}
