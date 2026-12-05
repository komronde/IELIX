import { useState, type FormEvent } from "react";
import { api } from "../api";
import { Icon } from "../components/Icon";
import { PageHeader, Segmented } from "../components/ui";
import { fmtDate } from "../format";
import { useStore } from "../store";
import { haptic } from "../telegram";
import type { MeResponse, User } from "../types";

const BANDS = [4, 4.5, 5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9];

export function ProfileForm({ user, onboarding }: { user: User; onboarding?: boolean }) {
  const { setMe, toast, handleError } = useStore();
  const [fullName, setFullName] = useState(user.full_name ?? user.first_name ?? "");
  const [target, setTarget] = useState<number>(user.target_band ?? 7);
  const [examType, setExamType] = useState<"academic" | "general">(user.exam_type);
  const [examDate, setExamDate] = useState(user.exam_date ?? "");
  const [language, setLanguage] = useState(user.native_language ?? "");
  const [busy, setBusy] = useState(false);

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    try {
      const data = await api.put<MeResponse>("/api/profile", {
        full_name: fullName.trim(),
        target_band: target,
        exam_type: examType,
        exam_date: examDate || null,
        native_language: language.trim() || null,
      });
      setMe(data);
      haptic.success();
      toast(onboarding ? "Profile created. Let's start!" : "Profile saved", "success");
    } catch (err) {
      handleError(err);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card stack" onSubmit={submit}>
      <label className="field">
        <span>Your name</span>
        <input value={fullName} onChange={(e) => setFullName(e.target.value)} minLength={2} maxLength={80} required placeholder="Full name" autoComplete="name" />
      </label>

      <div className="field">
        <span>Exam type</span>
        <Segmented
          value={examType}
          onChange={setExamType}
          options={[{ value: "academic", label: "Academic" }, { value: "general", label: "General Training" }]}
        />
      </div>

      <div className="field">
        <span>Target band</span>
        <div className="chips">
          {BANDS.map((b) => (
            <button type="button" key={b} className={`chip-btn ${b === target ? "active" : ""}`} onClick={() => { haptic.select(); setTarget(b); }}>
              {b.toFixed(1)}
            </button>
          ))}
        </div>
      </div>

      <label className="field">
        <span>Exam date <em>(optional)</em></span>
        <input type="date" value={examDate} min={new Date().toISOString().slice(0, 10)} onChange={(e) => setExamDate(e.target.value)} />
      </label>

      <label className="field">
        <span>Native language <em>(optional)</em></span>
        <input value={language} onChange={(e) => setLanguage(e.target.value)} maxLength={40} placeholder="e.g. Uzbek, Russian, Arabic" />
      </label>

      <button className="btn btn-primary" disabled={busy}>{busy ? "Saving…" : onboarding ? "Continue" : "Save changes"}</button>
    </form>
  );
}

export function Onboarding({ user }: { user: User }) {
  return (
    <div className="stack fade-in">
      <header className="onboard-hero">
        <div className="brand big">IELIX</div>
        <h1>Let's set up your profile</h1>
        <p className="muted">Tell us about your goal so your feedback is calibrated to your target band.</p>
      </header>
      <ProfileForm user={user} onboarding />
    </div>
  );
}

export function ProfilePage() {
  const { me, push } = useStore();
  if (!me) return null;
  const { user, access } = me;
  const state = access.state === "none" ? "No active plan" : access.state === "trial" ? "Free trial" : `${access.state.toUpperCase()} plan`;
  return (
    <div className="stack fade-in">
      <PageHeader title="Profile" />
      <section className="card profile-head">
        <div className="avatar big">{user.photo_url ? <img src={user.photo_url} alt="" /> : (user.full_name || user.first_name || "?").charAt(0).toUpperCase()}</div>
        <div>
          <h3>{user.full_name || user.first_name}</h3>
          <p className="muted small">{user.username ? `@${user.username}` : `ID ${user.telegram_id}`} · joined {fmtDate(user.created_at)}</p>
        </div>
      </section>

      <button className="card list-row" onClick={() => push({ name: "plans" })}>
        <span className="plan-icon"><Icon name={access.state === "vip" ? "crown" : "star"} size={20} /></span>
        <div className="grow">
          <strong>{state}</strong>
          <p className="muted small">
            {access.expires_at ? `Active until ${fmtDate(access.paid_until ?? access.expires_at, true)}` : access.trial_available ? "Free trial available" : "Tap to see plans"}
          </p>
        </div>
        <Icon name="chevron" />
      </button>

      <h3 className="section-title">Edit details</h3>
      <ProfileForm user={user} />
    </div>
  );
}
