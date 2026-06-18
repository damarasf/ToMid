import { useEffect, useRef } from "react";

interface Props {
  /** Isi MIDI dalam base64 (dari backend). */
  midiBase64: string;
}

/**
 * Player + Visualizer MIDI berbasis web component Magenta (html-midi-player).
 * <midi-player> memutar hasil sintesis audio; <midi-visualizer> menampilkan piano roll
 * interaktif yang bergerak sinkron dengan pemutaran.
 */
export default function MidiPlayer({ midiBase64 }: Props) {
  const playerRef = useRef<HTMLElement>(null);
  const visualizerRef = useRef<HTMLElement>(null);

  const src = `data:audio/midi;base64,${midiBase64}`;

  // Tautkan player ke visualizer setelah keduanya ter-mount.
  useEffect(() => {
    const player = playerRef.current as (HTMLElement & { addVisualizer?: any }) | null;
    const visualizer = visualizerRef.current;
    if (player && visualizer) {
      // Properti `visualizer` pada midi-player menerima elemen/selektor.
      (player as any).addVisualizer?.(visualizer);
    }
  }, [midiBase64]);

  return (
    <div className="flex flex-col gap-4">
      <midi-visualizer
        ref={visualizerRef as any}
        type="piano-roll"
        src={src}
        class="rounded-xl border border-slate-200 bg-slate-50 p-2 dark:border-slate-800 dark:bg-slate-950"
      />
      <midi-player
        ref={playerRef as any}
        src={src}
        sound-font="https://storage.googleapis.com/magentadata/js/soundfonts/sgm_plus"
      />
    </div>
  );
}
