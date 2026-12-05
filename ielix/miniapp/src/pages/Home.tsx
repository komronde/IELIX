import { useEffect, useState } from "react";
import { api } from "../api";
import { Icon } from "../components/Icon";
import { ModuleBadge, Spinner } from "../components/ui";
import { daysUntil, fmtBand, fmtDate, fmtDuration, MODULE_META, MODULES } from "../format";
import { useStore } from "../store";
import { haptic } from "../telegram";
import type { Attempt, MeResponse, ProgressData } from "../types";

function useCountdown(expiresAt: string | null): number {
  const [left, setLeft] = useState(() => (expiresAt ? (new Date(expiresAt).getTime() - Date.now()) / 1000 : 0));
  useEffect(() => {
    if (!expiresAt) return;
    const tick = () => setLeft(Math.max(0, (new Date(expiresAt).getTime() - Date.now()) / 1000));
    tick();
    const t = window.setInterval(tick, 1000);
    return () => window.clearInterval(t);
  }, [expiresAt]);
  return left;
}

export function HomePage() {
  const { me, push, setMe, toast, handleError, refresh } = useStore();
  const [recent, setRecent] = useState<Attempt[] | null>(null);
  const [progress, setProgress] = useState<ProgressData | null>(null);
  const [busy, setBusy] = useState(false);
  const left = useCountdown(me?.access.expires_at ?? null);

  useEffect(() => {
    api.get<{ items: Attempt[] }>("/api/attempts?limit=3").then((r) => setRecent(r.items)).catch(() => setRecent([]));
    api.get<ProgressData>("/api/progress").then(setProgress).catch(() => undefined);
  }, []);

  // When a trial/plan runs out while the screen is open, re-sync with the server.
  useEffect(() => {
    if (me?.access.active && me.access.expires_at && left <= 0) void refresh();
  }, [left, me, refresh]);

  if (!me) return <Spinner />;
  const { user, access } = me;
  const name = user.full_name || user.first_name || "there";

  const startTrial = async () => {
    setBusy(true);
    try {
      setMe(await api.post<MeResponse>("/api/billing/trial"));
      haptic.success();
      toast("Free trial activated — 24 hours of full access!", "success");
    } catch (e) {
      handleError(e);
    } finally {
      setBusy(false);
    }
  };

  const examDays = user.exam_date ? daysUntil(user.exam_date) : null;

  return (
    <div className="stack fade-in">
      <header className="hello">
        <div className="avatar">{user.photo_url ? <img src={user.photo_url} alt="" /> : name.charAt(0).toUpperCase()}</div>
        <div>
          <p className="muted small">Welcome back</p>
          <h1>{name}</h1>
        </div>
        <div className="brand">IELIX</div>
      </header>

      {access.state === "none" ? (
        access.trial_available ? (
          <section className="card promo">
            <span className="chip gold"><Icon name="gift" size={14} /> One-time offer</span>
            <h2>Try IELIX free for {access.trial_hours} hours</h2>
            <p>Full access to Writing, Speaking, Reading and Listening. No payment needed.</p>
            <button className="btn btn-light" onClick={startTrial} disabled={busy}>{busy ? "Activating…" : "Start free trial"}</button>
          </section>
        ) : (
          <section className="card promo expired">
            <span className="chip"><Icon name="lock" size={14} /> No active plan</span>
            <h2>Keep your momentum going</h2>
            <p>Your free trial has ended. Pick a plan to continue practising.</p>
            <button className="btn btn-light" onClick={() => push({ name: "plans" })}>View plans</button>
          </section>
        )
      ) : (
        <section className="card access-card">
          <div className="access-top">
            <span className={`chip ${access.state === "trial" ? "gold" : "accent"}`}>
              <Icon name={access.state === "vip" ? "crown" : access.state === "trial" ? "clock" : "star"} size={14} />
              {access.state === "trial" ? "Free trial" : `${access.state.toUpperCase()} plan`}
            </span>
            <button className="btn-link" onClick={() => push({ name: "plans" })}>
              {access.state === "trial" ? "Upgrade" : "Manage"} <Icon name="chevron" size={14} />
            </button>
          </div>
          {access.state === "trial" ? (
            <>
              <p className="countdown">{fmtDuration(left)}</p>
              <p className="muted small">left in your free trial</p>
            </>
          ) : (
            <>
              <p className="countdown small-count">{fmtDate(access.paid_until ?? access.expires_at ?? "", false)}</p>
              <p className="muted small">plan active until</p>
            </>
          )}
        </section>
      )}

      <section className="stat-row">
        <div className="card stat">
          <Icon name="flame" size={18} />
          <strong>{progress?.streak_days ?? 0}</strong>
          <span>day streak</span>
        </div>
        <div className="card stat">
          <Icon name="target" size={18} />
          <strong>{fmtBand(user.target_band)}</strong>
          <span>target band</span>
        </div>
        <div className="card stat">
          <Icon name="chart" size={18} />
          <strong>{fmtBand(progress?.overall_recent_band)}</strong>
          <span>recent avg</span>
        </div>
      </section>

      {examDays !== null && examDays >= 0 ? (
        <div className="card notice">
          <Icon name="clock" size={18} />
          <span><b>{examDays}</b> day{examDays === 1 ? "" : "s"} until your exam · {fmtDate(user.exam_date ?? "")}</span>
        </div>
      ) : null}

      <section>
        <h3 className="section-title">Practice</h3>
        <div className="module-grid">
          {MODULES.map((m) => (
            <button key={m} className={`card module-tile tone-${MODULE_META[m].tone}`} onClick={() => { haptic.tap(); push({ name: m }); }}>
              <ModuleBadge module={m} size={44} />
              <strong>{MODULE_META[m].label}</strong>
              <span className="muted small">
                {access.limits[m] === null ? "Unlimited" : access.active ? `${access.used[m]}/${access.limits[m]} used` : "Locked"}
              </span>
            </button>
          ))}
        </div>
      </section>

      <section>
        <h3 className="section-title">Recent attempts</h3>
        {recent === null ? (
          <Spinner />
        ) : recent.length === 0 ? (
          <div className="card muted center">No attempts yet — pick a module above to begin.</div>
        ) : (
          <div className="stack-sm">
            {recent.map((a) => (
              <button key={a.id} className="card list-row" onClick={() => push({ name: "attempt", id: a.id })}>
                <ModuleBadge module={a.module} size={38} />
                <div className="grow">
                  <strong>{a.title}</strong>
                  <p className="muted small">{fmtDate(a.created_at, true)}</p>
                </div>
                <span className="band-pill">{fmtBand(a.band)}</span>
              </button>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
