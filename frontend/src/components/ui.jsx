import { useEffect, useRef, useState } from "react";
import { api } from "../api.js";
import { bboxOf, JOB_STATUS, PLATE_STATUS } from "../format.js";

const TONES = {
  good: "bg-[#0aac23]/10 text-[#006c10] ring-[#0aac23]/40",
  warning: "bg-[#fbb315]/15 text-[#7a5200] ring-[#fbb315]/60",
  serious: "bg-[#f18a59]/15 text-[#8a3b12] ring-[#f18a59]/60",
  critical: "bg-[#dc3c3d]/10 text-[#a32223] ring-[#dc3c3d]/50",
  neutral: "bg-gray-100 text-gray-700 ring-gray-300",
};

export function Badge({ status, kind = "plate" }) {
  const info = (kind === "job" ? JOB_STATUS : PLATE_STATUS)[status] ?? {
    label: status ?? "—",
    tone: "neutral",
    icon: "",
  };
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ring-1 ${TONES[info.tone]}`}
    >
      <span aria-hidden="true">{info.icon}</span>
      {info.label}
    </span>
  );
}

export function PlateText({ text, className = "" }) {
  if (!text) return <span className="text-gray-400">—</span>;
  const match = text.match(/^(\d+)(\D+)(\d+)$/);
  const shown = match ? `${match[1]} | ${match[2]} | ${match[3]}` : text;
  return <span className={`plate-text whitespace-nowrap font-mono font-semibold ${className}`}>{shown}</span>;
}

export function Card({ title, children, className = "" }) {
  return (
    <section className={`rounded-xl bg-white p-5 shadow-sm ring-1 ring-gray-200 ${className}`}>
      {title && <h2 className="mb-3 text-sm font-semibold text-gray-600">{title}</h2>}
      {children}
    </section>
  );
}

export function StatTile({ label, value, hint }) {
  return (
    <div className="rounded-xl bg-white p-5 shadow-sm ring-1 ring-gray-200">
      <div className="text-sm text-gray-500">{label}</div>
      <div className="mt-1 text-3xl font-semibold tabular-nums">{value}</div>
      {hint && <div className="mt-1 text-xs text-gray-500">{hint}</div>}
    </div>
  );
}

export function ErrorBox({ error }) {
  if (!error) return null;
  return (
    <div role="alert" className="rounded-lg bg-[#dc3c3d]/10 px-4 py-3 text-sm text-[#a32223] ring-1 ring-[#dc3c3d]/40">
      {error.message ?? String(error)}
    </div>
  );
}

const BOX_COLORS = { completed: "#0aac23", low_confidence: "#fbb315", not_recognized: "#f18a59" };

// Image + boîtes des plaques dessinées en SVG dans le repère de l'image d'origine.
export function ImageWithBoxes({ src, plates, alt = "Image analysée" }) {
  const [size, setSize] = useState(null);
  return (
    <div className="relative inline-block max-w-full">
      <img
        src={src}
        alt={alt}
        className="block max-h-[60vh] max-w-full rounded-lg"
        onLoad={(e) => setSize([e.currentTarget.naturalWidth, e.currentTarget.naturalHeight])}
      />
      {size && (
        <svg
          className="pointer-events-none absolute inset-0 h-full w-full"
          viewBox={`0 0 ${size[0]} ${size[1]}`}
          preserveAspectRatio="none"
          aria-hidden="true"
        >
          {plates.map((plate, i) => {
            const [x1, y1, x2, y2] = bboxOf(plate.bounding_box ?? plate.bbox);
            return (
              <g key={i}>
                <rect
                  x={x1}
                  y={y1}
                  width={x2 - x1}
                  height={y2 - y1}
                  fill="none"
                  stroke={BOX_COLORS[plate.status] ?? "#666"}
                  strokeWidth={Math.max(2, size[0] / 300)}
                  rx="3"
                />
                <text
                  x={x1}
                  y={Math.max(y1 - size[1] / 120, size[1] / 40)}
                  fontSize={Math.max(12, size[0] / 45)}
                  fill="#fff"
                  stroke="#000"
                  strokeWidth={Math.max(2, size[0] / 400)}
                  paintOrder="stroke"
                  fontWeight="600"
                >
                  {i + 1}
                </text>
              </g>
            );
          })}
        </svg>
      )}
    </div>
  );
}

// Recadre une plaque à partir d'une image déjà chargée dans le navigateur.
export function LocalCrop({ src, box }) {
  const canvas = useRef(null);
  useEffect(() => {
    const image = new Image();
    image.onload = () => {
      const [x1, y1, x2, y2] = bboxOf(box);
      const w = Math.max(1, x2 - x1);
      const h = Math.max(1, y2 - y1);
      const node = canvas.current;
      if (!node) return;
      node.width = w;
      node.height = h;
      node.getContext("2d").drawImage(image, x1, y1, w, h, 0, 0, w, h);
    };
    image.src = src;
  }, [src, box]);
  return <canvas ref={canvas} className="h-12 w-auto rounded ring-1 ring-gray-300" aria-label="Plaque extraite" />;
}

// Image protégée par le jeton : chargée via fetch puis affichée depuis une URL blob locale.
export function useAuthBlob(path) {
  const [state, setState] = useState({ url: null, error: null });
  useEffect(() => {
    if (!path) return undefined;
    let url = null;
    let cancelled = false;
    setState({ url: null, error: null });
    api
      .mediaBlobUrl(path)
      .then((value) => {
        url = value;
        if (!cancelled) setState({ url: value, error: null });
      })
      .catch((error) => !cancelled && setState({ url: null, error }));
    return () => {
      cancelled = true;
      if (url) URL.revokeObjectURL(url);
    };
  }, [path]);
  return state;
}

export function AuthImage({ path, alt, className }) {
  const { url, error } = useAuthBlob(path);
  if (error) return <span className="text-xs text-gray-500">{error.status === 404 ? "Fichier absent" : "Image indisponible"}</span>;
  if (!url) return <span className="text-xs text-gray-400">Chargement…</span>;
  return <img src={url} alt={alt} className={className} />;
}

export function FilePicker({ accept, onFile, label, disabled }) {
  const [dragging, setDragging] = useState(false);
  return (
    <label
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        if (!disabled && e.dataTransfer.files[0]) onFile(e.dataTransfer.files[0]);
      }}
      className={`flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed px-6 py-10 text-center transition ${
        dragging ? "border-[#257de0] bg-[#257de0]/5" : "border-gray-300 bg-white hover:border-gray-400"
      } ${disabled ? "pointer-events-none opacity-60" : ""}`}
    >
      <span className="text-sm font-medium">{label}</span>
      <span className="mt-1 text-xs text-gray-500">Glisser un fichier ici ou cliquer pour choisir</span>
      <input
        type="file"
        accept={accept}
        className="sr-only"
        disabled={disabled}
        onChange={(e) => e.target.files[0] && onFile(e.target.files[0])}
      />
    </label>
  );
}

// Ville ou province du code de fin de plaque ; rien si la plaque n'est pas lue ou le code inconnu.
export function Province({ name, className = "" }) {
  return name ? <span className={`text-xs text-gray-500 ${className}`}>{name}</span> : null;
}
