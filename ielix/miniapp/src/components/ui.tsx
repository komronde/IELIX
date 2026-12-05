import { useEffect, useState, type ReactNode } from "react";
import { MODULE_META } from "../format";
import { haptic } from "../telegram";
import type { Module } from "../types";
import { Icon } from "./Icon";
import { useStore } from "../store";

export function Spinner({ label }: { label?: string }) {
  return (
    <div className="center-block" role="status">
      <div className="spinner" />
      {label ? <p className="muted">{label}</p> : null}
    </div>
  );
}

export function PageHeader({ title, subtitle, back }: { title: string; subtitle?: string; back?: boolean }) {
  const { back: goBack, canGoBack } = useStore();
  return (
    <header className="page-header">
      {back && canGoBack ? (
        <button className="icon-btn" onClick={() => { haptic.tap(); goBack(); }} aria-label="Back">
          <Icon name="back" />
        </button>
      ) : null}
      <div>
        <h1>{title}</h1>
        {subtitle ? <p className="muted">{subtitle}</p> : null}
      </div>
    </header>
  );
}

export function Segmented<T extends string>({
  value,
  options,
  onChange,
}: {
  value: T;
  options: { value: T; label: string }[];
  onChange: (v: T) => void;
}) {
  return (
    <div className="segmented" role="tablist">
      {options.map((o) => (
        <button
          key={o.value}
          role="tab"
          aria-selected={o.value === value}
          className={o.value === value ? "active" : ""}
          onClick={() => { haptic.select(); onChange(o.value); }}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}

export function ModuleBadge({ module, size = 40 }: { module: Module; size?: number }) {
  const meta = MODULE_META[module];
  return (
    <span className={`mod-badge tone-${meta.tone}`} style={{ width: size, height: size }}>
      <Icon name={meta.icon} size={Math.round(size * 0.5)} />
    </span>
  );
}

export function Toast() {
  const { toastState } = useStore();
  if (!toastState) return null;
  return (
    <div className={`toast toast-${toastState.kind}`} role="alert" key={toastState.id}>
      {toastState.message}
    </div>
  );
}

export function EmptyState({ icon, title, text, action }: { icon: string; title: string; text?: string; action?: ReactNode }) {
  return (
    <div className="empty">
      <div className="empty-icon"><Icon name={icon} size={26} /></div>
      <h3>{title}</h3>
      {text ? <p className="muted">{text}</p> : null}
      {action}
    </div>
  );
}

/** Rotating status lines shown while Gemini is working. */
export function AiLoading({ lines }: { lines: string[] }) {
  const [i, setI] = useState(0);
  useEffect(() => {
    const t = window.setInterval(() => setI((n) => (n + 1) % lines.length), 2600);
    return () => window.clearInterval(t);
  }, [lines.length]);
  return (
    <div className="ai-loading">
      <div className="orb"><span /><span /><span /></div>
      <h3>Examiner at work</h3>
      <p className="muted fade-swap" key={i}>{lines[i]}</p>
    </div>
  );
}

export function UsageBar({ used, limit }: { used: number; limit: number | null }) {
  if (limit === null) return <span className="chip">Unlimited</span>;
  const pct = Math.min(100, (used / Math.max(limit, 1)) * 100);
  return (
    <div className="usage">
      <div className="usage-track"><div className="usage-fill" style={{ width: `${pct}%` }} /></div>
      <span className="usage-text">{used}/{limit}</span>
    </div>
  );
}
