/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}

// Deklarasi custom element web component dari html-midi-player (Magenta)
// agar dikenali JSX/TypeScript.
declare namespace JSX {
  interface IntrinsicElements {
    "midi-player": React.DetailedHTMLProps<
      React.HTMLAttributes<HTMLElement>,
      HTMLElement
    > & {
      src?: string;
      "sound-font"?: string;
      visualizer?: string;
    };
    "midi-visualizer": React.DetailedHTMLProps<
      React.HTMLAttributes<HTMLElement>,
      HTMLElement
    > & {
      src?: string;
      type?: string;
    };
  }
}
