import { useState } from "react";
import { api } from "../api";
import { Icon } from "../components/Icon";
import { PageHeader } from "../components/ui";
import { fmtDate } from "../format";
import { useStore } from "../store";
import { haptic, tg } from "../telegram";
import type { MeResponse, Plan } from "../types";

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const TONES: Record<string, string> = { start: "emerald", pro: "violet", vip: "amber" };

function limitText(v: number | null, label: string): string {
  return v === null ? `Unlimited ${label}` : `${v} ${label}`;
}

export function PlansPage() {
  const { me, refresh, setMe, toast, handleError } = useStore();
  const [busy, setBusy] = useState<string | null>(null);
  if (!me) return null;
  const { access, plans } = me;

  const startTrial = async () => {
    setBusy("trial");
    try {
      setMe(await api.post<MeResponse>("/api/billing/trial"));
      haptic.success();
      toast("Free trial activated!", "success");
    } catch (e) {
      handleError(e);
    } finally {
      setBusy(null);
    }
  };

  const buy = async (plan: Plan) => {
    if (!tg) {
      toast("Open IELIX inside Telegram to pay with Stars.", "error");
      return;
    }
    setBusy(plan.code);
    try {
      const before = access.paid_until;
      const { invoice_link } = await api.post<{ invoice_link: string }>("/api/billing/invoice", { plan: plan.code });
      tg.openInvoice(invoice_link, async (status) => {
        if (status === "paid") {
          haptic.success();
          toast("Payment received — activating your plan…", "success");
          // The bot confirms the payment with the backend asynchronously; wait for it.
          for (let i = 0; i < 12; i++) {
            const fresh: MeResponse | null = await refresh();
            if (fresh && fresh.access.paid_until !== before) {
              toast(`${plan.name} plan is active. Enjoy!`, "success");
              break;
            }
            await sleep(1500);
          }
        } else if (status === "cancelled") {
          toast("Payment cancelled.");
        } else if (status === "failed") {
          toast("Payment failed. You were not charged.", "error");
        }
        setBusy(null);
      });
    } catch (e) {
      handleError(e);
      setBusy(null);
    }
  };

  const currentLabel =
    access.state === "trial" ? "Free trial" : access.state !== "none" ? `${access.state.toUpperCase()} plan` : null;

  return (
    <div className="stack fade-in">
      <PageHeader title="Choose your plan" subtitle="Pay once with Telegram Stars ⭐ · no auto-renewal" back />

      {currentLabel && access.expires_at ? (
        <div className="card notice">
          <Icon name="check" size={18} />
          <span>
            <b>{currentLabel}</b> active until {fmtDate(access.paid_until ?? access.expires_at, true)}
          </span>
        </div>
      ) : null}

      {access.trial_available ? (
        <section className="card trial-card">
          <div className="sheet-icon"><Icon name="gift" size={24} /></div>
          <div>
            <h3>Free {access.trial_hours}-hour trial</h3>
            <p className="muted small">One time only. Try all four modules before you pay.</p>
          </div>
          <button className="btn btn-primary" onClick={startTrial} disabled={busy !== null}>
            {busy === "trial" ? "…" : "Start"}
          </button>
        </section>
      ) : null}

      <div className="stack">
        {plans.map((plan) => {
          const featured = plan.code === "pro";
          const current = access.state === plan.code;
          return (
            <section key={plan.code} className={`card plan tone-${TONES[plan.code]} ${featured ? "featured" : ""}`}>
              {featured ? <span className="ribbon">Most popular</span> : null}
              <div className="plan-head">
                <span className="plan-icon"><Icon name={plan.code === "vip" ? "crown" : plan.code === "pro" ? "zap" : "star"} size={22} /></span>
                <div>
                  <h3>{plan.name}</h3>
                  <p className="muted small">{plan.tagline}</p>
                </div>
                <div className="price">
                  <strong>{plan.stars}</strong>
                  <span>⭐ / {plan.days}d</span>
                </div>
              </div>
              <ul className="check-list">
                {plan.highlights.map((h) => (
                  <li key={h}><Icon name="check" size={14} />{h}</li>
                ))}
              </ul>
              <p className="muted small">
                {limitText(plan.limits.writing, "Writing")} · {limitText(plan.limits.speaking, "Speaking")}
              </p>
              <button
                className={`btn ${featured ? "btn-primary" : "btn-ghost"}`}
                onClick={() => buy(plan)}
                disabled={busy !== null}
              >
                {busy === plan.code ? "Opening…" : current ? `Renew ${plan.name}` : `Get ${plan.name}`}
              </button>
            </section>
          );
        })}
      </div>
      <p className="muted small center">
        Plan changes take effect immediately; renewing the same plan adds {plans[0]?.days ?? 30} days after your current period.
      </p>
    </div>
  );
}
