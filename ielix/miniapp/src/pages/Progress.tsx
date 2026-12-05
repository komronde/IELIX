import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import { ActivityBars, BandRing, TrendChart } from "../components/Charts";
import { Icon } from "../components/Icon";
import { EmptyState, ModuleBadge, PageHeader, Segmented, Spinner } from "../components/ui";
import { fmtBand, fmtDate, MODULE_META, MODULES } from "../format";
import { useStore } from "../store";
import type { Attempt, Module, ProgressData } from "../types";

type Filter = "all" | Module;
const PAGE = 15;

export function ProgressPage() {
  const { me, push, handleError } = useStore();
  const [data, setData] = useState<ProgressData | null>(null);
  const [items, setItems] = useState<Attempt[]>([]);
  const [total, setTotal] = useState(0);
  const [filter, setFilter] = useState<Filter>("all");
  const [loadingMore, setLoadingMore] = useState(false);
  const [loadedList, setLoadedList] = useState(false);

  useEffect(() => {
    api.get<ProgressData>("/api/progress").then(setData).catch(handleError);
  }, [handleError]);

  const load = useCallback(
    async (reset: boolean, current: Attempt[]) => {
      setLoadingMore(true);
      try {
        const q = new URLSearchParams({ limit: String(PAGE), offset: String(reset ? 0 : current.length) });
        if (filter !== "all") q.set("module", filter);
        const r = await api.get<{ total: number; items: Attempt[] }>(`/api/attempts?${q}`);
        setItems(reset ? r.items : [...current, ...r.items]);
        setTotal(r.total);
      } catch (e) {
        handleError(e);
      } finally {
        setLoadingMore(false);
        setLoadedList(true);
      }
    },
    [filter, handleError],
  );

  useEffect(() => {
    setLoadedList(false);
    void load(true, []);
  }, [load]);

  if (!data) return <Spinner label="Loading your progress…" />;
  const target = data.target_band ?? me?.user.target_band ?? null;
  const gap = target !== null && data.overall_recent_band !== null ? target - data.overall_recent_band : null;

  return (
    <div className="stack fade-in">
      <PageHeader title="My Progress" subtitle="Your journey to the target band" />

      <section className="card hero-result">
        <BandRing band={data.overall_recent_band} size={124} label="Recent avg" />
        <div>
          <p className="eyebrow">Target {fmtBand(target)}</p>
          <p className="summary">
            {data.total_attempts === 0
              ? "Complete your first practice to see your trend."
              : gap === null
                ? `${data.total_attempts} attempts completed.`
                : gap <= 0
                  ? "You're at or above your target. Keep it consistent!"
                  : `${gap.toFixed(1)} band${gap === 1 ? "" : "s"} to go. Keep practising.`}
          </p>
          <span className="chip gold"><Icon name="flame" size={14} /> {data.streak_days} day streak</span>
        </div>
      </section>

      <section className="card">
        <h3 className="section-title">Band trend</h3>
        {data.trend.length === 0 ? <p className="muted">No scored attempts yet.</p> : <TrendChart points={data.trend} target={target} />}
      </section>

      <section className="module-grid">
        {MODULES.map((m) => {
          const s = data.modules[m];
          return (
            <div key={m} className={`card module-stat tone-${MODULE_META[m].tone}`}>
              <div className="row"><ModuleBadge module={m} size={32} /><strong>{MODULE_META[m].label}</strong></div>
              <div className="mini-stats">
                <div><b>{s.attempts}</b><span>attempts</span></div>
                <div><b>{fmtBand(s.average)}</b><span>avg</span></div>
                <div><b>{fmtBand(s.best)}</b><span>best</span></div>
              </div>
            </div>
          );
        })}
      </section>

      <section className="card">
        <h3 className="section-title">Last 14 days</h3>
        <ActivityBars days={data.activity} />
      </section>

      <section className="stack-sm">
        <h3 className="section-title">Attempt history</h3>
        <div className="scroll-x">
          <Segmented<Filter>
            value={filter}
            onChange={setFilter}
            options={[{ value: "all", label: "All" }, ...MODULES.map((m) => ({ value: m as Filter, label: MODULE_META[m].label }))]}
          />
        </div>
        {!loadedList ? (
          <Spinner />
        ) : items.length === 0 ? (
          <EmptyState icon="clock" title="No attempts here yet" text="Finished attempts appear here with full feedback." />
        ) : (
          <>
            {items.map((a) => (
              <button key={a.id} className="card list-row" onClick={() => push({ name: "attempt", id: a.id })}>
                <ModuleBadge module={a.module} size={38} />
                <div className="grow">
                  <strong>{a.title}</strong>
                  <p className="muted small">{fmtDate(a.created_at, true)}</p>
                </div>
                <span className="band-pill">{fmtBand(a.band)}</span>
              </button>
            ))}
            {items.length < total ? (
              <button className="btn btn-ghost" disabled={loadingMore} onClick={() => load(false, items)}>
                {loadingMore ? "Loading…" : `Load more (${total - items.length})`}
              </button>
            ) : null}
          </>
        )}
      </section>
    </div>
  );
}
