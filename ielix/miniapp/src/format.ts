import type { Module } from "./types";

export const MODULES: Module[] = ["writing", "speaking", "reading", "listening"];

export const MODULE_META: Record<Module, { label: string; icon: string; tone: string; blurb: string }> = {
  writing: { label: "Writing", icon: "pen", tone: "violet", blurb: "Task 1 & Task 2 graded on all 4 criteria" },
  speaking: { label: "Speaking", icon: "mic", tone: "cyan", blurb: "Record answers, get fluency & pronunciation feedback" },
  reading: { label: "Reading", icon: "book", tone: "amber", blurb: "Academic passages with instant band estimate" },
  listening: { label: "Listening", icon: "headphones", tone: "emerald", blurb: "Audio tests with full transcript review" },
};

export function fmtBand(band: number | null | undefined): string {
  return band === null || band === undefined ? "–" : band.toFixed(1);
}

export function fmtDate(iso: string, withTime = false): string {
  const d = new Date(iso);
  const opts: Intl.DateTimeFormatOptions = withTime
    ? { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }
    : { day: "numeric", month: "short", year: "numeric" };
  return d.toLocaleString(undefined, opts);
}

export function fmtDuration(totalSeconds: number): string {
  const s = Math.max(0, Math.floor(totalSeconds));
  const d = Math.floor(s / 86400);
  const h = Math.floor((s % 86400) / 3600);
  const m = Math.floor((s % 3600) / 60);
  const sec = s % 60;
  if (d > 0) return `${d}d ${h}h`;
  if (h > 0) return `${h}h ${String(m).padStart(2, "0")}m`;
  return `${m}:${String(sec).padStart(2, "0")}`;
}

export function fmtClock(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

export function countWords(text: string): number {
  return (text.match(/[A-Za-z0-9]+(?:['’-][A-Za-z0-9]+)*/g) ?? []).length;
}

export function bandTone(band: number | null | undefined): "good" | "mid" | "low" {
  if (band === null || band === undefined) return "low";
  if (band >= 7) return "good";
  if (band >= 5.5) return "mid";
  return "low";
}

export function daysUntil(iso: string): number {
  const target = new Date(iso + "T00:00:00").getTime();
  return Math.ceil((target - Date.now()) / 86400000);
}
