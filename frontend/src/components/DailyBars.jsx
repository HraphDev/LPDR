import { useState } from "react";

// Barres simples (une seule série) : nombre d'analyses par jour, avec infobulle au survol
// et un tableau équivalent pour les lecteurs d'écran.
export default function DailyBars({ days }) {
  const [hover, setHover] = useState(null);
  const max = Math.max(1, ...days.map((d) => d.count));
  const height = 140;
  const ticks = [...new Set([0, Math.ceil(max / 2), max])];
  return (
    <div>
      <div className="relative flex" style={{ height: height + 24 }}>
        <div className="relative mr-2 w-6 text-right text-[11px] text-[var(--text-secondary)]" style={{ height }}>
          {ticks.map((t) => (
            <span key={t} className="absolute right-0 -translate-y-1/2" style={{ top: height - (t / max) * height }}>
              {t}
            </span>
          ))}
        </div>
        <div className="relative flex flex-1 items-end gap-[2px]" style={{ height }}>
          {ticks.map((t) => (
            <div
              key={t}
              className="pointer-events-none absolute inset-x-0 border-t border-gray-100"
              style={{ top: height - (t / max) * height }}
            />
          ))}
          {days.map((d, i) => (
            <div
              key={d.day}
              className="relative flex h-full flex-1 items-end justify-center"
              onMouseEnter={() => setHover(i)}
              onMouseLeave={() => setHover(null)}
            >
              <div
                className="w-full max-w-7 rounded-t-[4px]"
                style={{
                  height: d.count ? Math.max(2, (d.count / max) * height) : 0,
                  background: "var(--series-1)",
                  opacity: hover === null || hover === i ? 1 : 0.55,
                }}
              />
              {hover === i && (
                <div className="absolute bottom-full z-10 mb-1 whitespace-nowrap rounded-md bg-gray-900 px-2 py-1 text-xs text-white shadow">
                  {d.label} : {d.count} analyse{d.count > 1 ? "s" : ""}
                </div>
              )}
              <span className="absolute -bottom-5 text-[10px] text-[var(--text-secondary)]">
                {i % 2 === days.length % 2 ? "" : d.short}
              </span>
            </div>
          ))}
        </div>
      </div>
      <table className="sr-only">
        <caption>Analyses par jour</caption>
        <tbody>
          {days.map((d) => (
            <tr key={d.day}>
              <th>{d.label}</th>
              <td>{d.count}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
