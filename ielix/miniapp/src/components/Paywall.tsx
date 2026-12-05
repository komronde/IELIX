import { useState } from "react";
import { api } from "../api";
import { useStore } from "../store";
import { haptic } from "../telegram";
import type { MeResponse } from "../types";
import { Icon } from "./Icon";

const COPY: Record<string, { title: string; text: string }> = {
  trial_available: {
    title: "Unlock IELIX",
    text: "Start your one-time free 24-hour trial and try every module — no payment needed.",
  },
  subscription_required: {
    title: "Your access has ended",
    text: "Choose a plan to continue practising and keep your progress growing.",
  },
  quota_exceeded: {
    title: "Limit reached",
    text: "You have used all attempts included in your current access. Upgrade to keep going.",
  },
};

export function Paywall() {
  const { paywall, closePaywall, me, setMe, push, toast, handleError, route, back } = useStore();
  const [busy, setBusy] = useState(false);
  if (!paywall) return null;

  const copy = COPY[paywall.code] ?? { title: "Access required", text: paywall.message };
  const canTrial = me?.access.trial_available ?? false;

  const dismiss = () => {
    closePaywall();
    // Content screens cannot work without access, so leave them.
    if (["writing", "speaking", "reading", "listening"].includes(route.name)) back();
  };

  const startTrial = async () => {
    setBusy(true);
    try {
      const data = await api.post<MeResponse>("/api/billing/trial");
      setMe(data);
      haptic.success();
      toast("Free trial activated — 24 hours of full access!", "success");
      closePaywall();
    } catch (e) {
      handleError(e);
    } finally {
      setBusy(false);
    }
  };

  const toPlans = () => {
    closePaywall();
    push({ name: "plans" });
  };

  return (
    <div className="overlay" role="dialog" aria-modal="true">
      <div className="sheet fade-up">
        <div className="sheet-icon"><Icon name={canTrial ? "gift" : "lock"} size={28} /></div>
        <h2>{canTrial && paywall.code !== "quota_exceeded" ? COPY.trial_available.title : copy.title}</h2>
        <p className="muted">{canTrial && paywall.code !== "quota_exceeded" ? COPY.trial_available.text : copy.text}</p>
        <div className="stack-sm" style={{ marginTop: 18 }}>
          {canTrial && paywall.code !== "quota_exceeded" ? (
            <button className="btn btn-primary" onClick={startTrial} disabled={busy}>
              {busy ? "Activating…" : "Start free 24h trial"}
            </button>
          ) : null}
          <button className={canTrial ? "btn btn-ghost" : "btn btn-primary"} onClick={toPlans}>
            <Icon name="star" size={16} /> View plans
          </button>
          <button className="btn btn-text" onClick={dismiss}>Not now</button>
        </div>
      </div>
    </div>
  );
}
