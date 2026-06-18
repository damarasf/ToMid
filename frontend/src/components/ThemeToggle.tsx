import { useEffect, useState } from "react";

/** Tombol toggle mode gelap/terang (menyimpan preferensi di localStorage). */
export default function ThemeToggle() {
  const [dark, setDark] = useState<boolean>(() => {
    const saved = localStorage.getItem("theme");
    if (saved) return saved === "dark";
    return document.documentElement.classList.contains("dark");
  });

  useEffect(() => {
    const root = document.documentElement;
    root.classList.toggle("dark", dark);
    localStorage.setItem("theme", dark ? "dark" : "light");
  }, [dark]);

  return (
    <button
      type="button"
      onClick={() => setDark((d) => !d)}
      aria-label={dark ? "Aktifkan mode terang" : "Aktifkan mode gelap"}
      className="rounded-lg border border-slate-300 p-2 text-lg transition hover:bg-slate-200 dark:border-slate-700 dark:hover:bg-slate-800"
    >
      {dark ? "☀️" : "🌙"}
    </button>
  );
}
