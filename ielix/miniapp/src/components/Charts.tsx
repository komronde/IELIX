import { useId } from "react";
import type { Chart, ProgressData } from "../types";

const COLORS = ["#7c5cff", "#38bdf8", "#f5b94b", "#34d399"];

export function BandRing({ band, size = 120, label }: { band: number | null; size?: number; label?: string }) {
  const r = (size - 14) / 2;
  const c = 2 * Math.PI * r;
  const pct = band ? Math.min(band / 9, 1) : 0;
  const id = useId();
  return (
    <div className="band-ring" style={{ width: size, height: size }}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <defs>
          <linearGradient id={id} x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#7c5cff" />
            <stop offset="100%" stopColor="#38bdf8" />
          </linearGradient>
        </defs>
        <circle cx={size / 2} cy={size / 2} r={r} className="ring-bg" strokeWidth="10" fill="none" />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={`url(#${id})`}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray={`${c * pct} ${c}`}
          transform={`rotate(-90 ${size / 2} ${size / 2})`}
          style={{ transition: "stroke-dasharray 0.9s cubic-bezier(.2,.8,.2,1)" }}
        />
      </svg>
      <div className="band-ring-text">
        <strong style={{ fontSize: size * 0.3 }}>{band === null ? "–" : band.toFixed(1)}</strong>
        {label ? <span>{label}</span> : null}
      </div>
    </div>
  );
}

/** Renders the Writing Task 1 chart supplied by the backend (bar or line). */
export function PromptChart({ chart }: { chart: Chart }) {
  const W = 320;
  const H = 200;
  const pad = { l: 34, r: 10, t: 12, b: 28 };
  const all = chart.series.flatMap((s) => s.values);
  const maxRaw = Math.max(...all, 1);
  const step = niceStep(maxRaw / 4);
  const max = Math.ceil(maxRaw / step) * step;
  const iw = W - pad.l - pad.r;
  const ih = H - pad.t - pad.b;
  const y = (v: number) => pad.t + ih - (v / max) * ih;
  const ticks = Array.from({ length: Math.round(max / step) + 1 }, (_, i) => i * step);
  const n = chart.labels.length;

  return (
    <figure className="chart">
      <figcaption>{chart.title}</figcaption>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={chart.title}>
        {ticks.map((t) => (
          <g key={t}>
            <line x1={pad.l} x2={W - pad.r} y1={y(t)} y2={y(t)} className="grid-line" />
            <text x={pad.l - 6} y={y(t) + 3} textAnchor="end" className="axis-text">{t}</text>
          </g>
        ))}
        {chart.kind === "bar"
          ? chart.labels.map((label, i) => {
              const gw = iw / n;
              const bw = Math.min(26, (gw * 0.7) / chart.series.length);
              const start = pad.l + gw * i + (gw - bw * chart.series.length) / 2;
              return (
                <g key={label}>
                  {chart.series.map((s, si) => (
                    <rect
                      key={s.name}
                      x={start + si * bw}
                      y={y(s.values[i])}
                      width={bw - 2}
                      height={pad.t + ih - y(s.values[i])}
                      rx="3"
                      fill={COLORS[si % COLORS.length]}
                    />
                  ))}
                  <text x={pad.l + gw * i + gw / 2} y={H - 10} textAnchor="middle" className="axis-text">{label}</text>
                </g>
              );
            })
          : (
            <>
              {chart.series.map((s, si) => (
                <g key={s.name}>
                  <polyline
                    fill="none"
                    stroke={COLORS[si % COLORS.length]}
                    strokeWidth="2.5"
                    strokeLinejoin="round"
                    points={s.values.map((v, i) => `${pad.l + (iw / Math.max(n - 1, 1)) * i},${y(v)}`).join(" ")}
                  />
                  {s.values.map((v, i) => (
                    <circle key={i} cx={pad.l + (iw / Math.max(n - 1, 1)) * i} cy={y(v)} r="3" fill={COLORS[si % COLORS.length]} />
                  ))}
                </g>
              ))}
              {chart.labels.map((label, i) => (
                <text key={label} x={pad.l + (iw / Math.max(n - 1, 1)) * i} y={H - 10} textAnchor="middle" className="axis-text">{label}</text>
              ))}
            </>
          )}
      </svg>
      <div className="legend">
        {chart.series.map((s, i) => (
          <span key={s.name}><i style={{ background: COLORS[i % COLORS.length] }} />{s.name}</span>
        ))}
      </div>
    </figure>
  );
}

function niceStep(raw: number): number {
  const pow = Math.pow(10, Math.floor(Math.log10(raw || 1)));
  const f = raw / pow;
  const nice = f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10;
  return nice * pow;
}

export function TrendChart({ points, target }: { points: ProgressData["trend"]; target: number | null }) {
  const data = points.filter((p) => p.band !== null) as { band: number; created_at: string }[];
  const id = useId();
  const W = 320;
  const H = 150;
  const pad = { l: 26, r: 10, t: 10, b: 18 };
  const iw = W - pad.l - pad.r;
  const ih = H - pad.t - pad.b;
  const lo = 3;
  const hi = 9;
  const y = (v: number) => pad.t + ih - ((Math.min(Math.max(v, lo), hi) - lo) / (hi - lo)) * ih;
  const x = (i: number) => pad.l + (data.length <= 1 ? iw / 2 : (iw / (data.length - 1)) * i);
  const line = data.map((p, i) => `${x(i)},${y(p.band)}`).join(" ");
  const area = data.length > 1 ? `${x(0)},${pad.t + ih} ${line} ${x(data.length - 1)},${pad.t + ih}` : "";

  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="trend" role="img" aria-label="Band score trend">
      <defs>
        <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#7c5cff" stopOpacity="0.45" />
          <stop offset="100%" stopColor="#7c5cff" stopOpacity="0" />
        </linearGradient>
      </defs>
      {[3, 5, 7, 9].map((t) => (
        <g key={t}>
          <line x1={pad.l} x2={W - pad.r} y1={y(t)} y2={y(t)} className="grid-line" />
          <text x={pad.l - 6} y={y(t) + 3} textAnchor="end" className="axis-text">{t}</text>
        </g>
      ))}
      {target ? (
        <g>
          <line x1={pad.l} x2={W - pad.r} y1={y(target)} y2={y(target)} stroke="#f5b94b" strokeDasharray="4 4" strokeWidth="1.5" />
          <text x={W - pad.r} y={y(target) - 4} textAnchor="end" fill="#f5b94b" className="axis-text">Target {target.toFixed(1)}</text>
        </g>
      ) : null}
      {area ? <polygon points={area} fill={`url(#${id})`} /> : null}
      {data.length > 1 ? <polyline points={line} fill="none" stroke="#7c5cff" strokeWidth="2.5" strokeLinejoin="round" /> : null}
      {data.map((p, i) => (
        <circle key={i} cx={x(i)} cy={y(p.band)} r={i === data.length - 1 ? 4.5 : 3} fill="#fff" stroke="#7c5cff" strokeWidth="2" />
      ))}
    </svg>
  );
}

export function ActivityBars({ days }: { days: ProgressData["activity"] }) {
  const max = Math.max(...days.map((d) => d.count), 1);
  return (
    <div className="activity">
      {days.map((d) => (
        <div key={d.date} className="activity-col" title={`${d.date}: ${d.count}`}>
          <div className="activity-bar" style={{ height: `${Math.max(6, (d.count / max) * 100)}%`, opacity: d.count ? 1 : 0.25 }} />
          <span>{new Date(d.date + "T00:00:00").toLocaleDateString(undefined, { weekday: "narrow" })}</span>
        </div>
      ))}
    </div>
  );
}
