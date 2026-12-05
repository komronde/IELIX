import { useEffect, useState } from "react";
import { api } from "../api";
import { Feedback } from "../components/Feedback";
import { Icon } from "../components/Icon";
import { AiLoading, PageHeader, Segmented, Spinner } from "../components/ui";
import { countWords, fmtClock } from "../format";
import { recorderSupported, useRecorder } from "../hooks";
import { useStore } from "../store";
import { haptic } from "../telegram";
import type { AIResult, Access, Attempt, SpeakingPrompt } from "../types";

type Part = "part1" | "part2" | "part3";
type Phase = "pick" | "answer" | "loading" | "result";
const MAX_SECONDS = 180;

const PART_INFO: Record<Part, string> = {
  part1: "Short answers about familiar topics. Aim for about 2 minutes.",
  part2: "Prepare for 1 minute, then speak for 1–2 minutes using the cue card.",
  part3: "Abstract discussion questions. Give extended, reasoned answers.",
};

function extension(type: string): string {
  if (type.includes("mp4") || type.includes("aac")) return "m4a";
  if (type.includes("ogg")) return "ogg";
  return "webm";
}

export function SpeakingPage() {
  const { handleError, setAccess } = useStore();
  const [prompts, setPrompts] = useState<SpeakingPrompt[] | null>(null);
  const [audioOk, setAudioOk] = useState(true);
  const [part, setPart] = useState<Part>("part1");
  const [selected, setSelected] = useState<SpeakingPrompt | null>(null);
  const [phase, setPhase] = useState<Phase>("pick");
  const [mode, setMode] = useState<"voice" | "text">(recorderSupported() ? "voice" : "text");
  const [typed, setTyped] = useState("");
  const [attempt, setAttempt] = useState<Attempt | null>(null);
  const rec = useRecorder(MAX_SECONDS);

  useEffect(() => {
    api
      .get<{ prompts: SpeakingPrompt[]; audio_supported: boolean }>("/api/speaking/prompts")
      .then((r) => {
        setPrompts(r.prompts);
        setAudioOk(r.audio_supported);
        if (!r.audio_supported) setMode("text");
      })
      .catch(handleError);
  }, [handleError]);

  if (prompts === null) return <Spinner label="Loading prompts…" />;

  const submit = async () => {
    if (!selected) return;
    const form = new FormData();
    form.append("prompt_id", selected.id);
    if (mode === "voice" && rec.blob) form.append("audio", rec.blob, `answer.${extension(rec.blob.type)}`);
    else form.append("transcript", typed);
    setPhase("loading");
    try {
      const r = await api.upload<{ attempt: Attempt; access: Access }>("/api/speaking/evaluate", form);
      setAttempt(r.attempt);
      setAccess(r.access);
      haptic.success();
      setPhase("result");
    } catch (e) {
      handleError(e);
      setPhase("answer");
    }
  };

  const restart = () => {
    rec.reset();
    setTyped("");
    setSelected(null);
    setAttempt(null);
    setPhase("pick");
  };

  if (phase === "loading") {
    return (
      <AiLoading
        lines={[
          mode === "voice" ? "Listening to your recording…" : "Reading your answer…",
          "Transcribing what you said…",
          "Assessing fluency and coherence…",
          "Checking vocabulary and grammar…",
          mode === "voice" ? "Evaluating pronunciation…" : "Preparing feedback…",
        ]}
      />
    );
  }

  if (phase === "result" && attempt?.result) {
    return (
      <div className="stack">
        <PageHeader title="Speaking result" subtitle={attempt.title} back />
        <Feedback result={attempt.result as AIResult} kind="speaking" />
        <button className="btn btn-primary" onClick={restart}>Practise another topic</button>
      </div>
    );
  }

  if (phase === "answer" && selected) {
    const canSubmit = mode === "voice" ? rec.state === "recorded" && !!rec.blob : countWords(typed) >= 15;
    return (
      <div className="stack fade-in">
        <PageHeader title={`Part ${selected.part.slice(-1)} · ${selected.topic}`} back />
        <section className="card">
          {selected.cue_card ? (
            <>
              <p className="eyebrow">Cue card</p>
              <p className="prose"><b>{selected.cue_card.title}</b></p>
              <p className="muted small">You should say:</p>
              <ul className="bullets">{selected.cue_card.bullets.map((b) => <li key={b}>{b}</li>)}</ul>
            </>
          ) : (
            <>
              <p className="eyebrow">Examiner questions</p>
              <ol className="numbered">{selected.questions?.map((q) => <li key={q}>{q}</li>)}</ol>
            </>
          )}
          <p className="muted small">{PART_INFO[selected.part]}</p>
        </section>

        {audioOk ? (
          <Segmented
            value={mode}
            onChange={(m) => { rec.reset(); setMode(m); }}
            options={[{ value: "voice", label: "🎙 Record" }, { value: "text", label: "⌨️ Type" }]}
          />
        ) : null}

        {mode === "voice" ? (
          <section className="card recorder">
            <div className={`rec-visual ${rec.state}`}>
              <span /><span /><span /><span /><span />
            </div>
            <p className="rec-time">{fmtClock(rec.seconds)}<small> / {fmtClock(MAX_SECONDS)}</small></p>

            {rec.state === "idle" && (
              <button className="rec-btn" onClick={() => { haptic.tap(); void rec.start(); }} aria-label="Start recording">
                <Icon name="mic" size={30} />
              </button>
            )}
            {rec.state === "recording" && (
              <button className="rec-btn live" onClick={() => { haptic.tap(); rec.stop(); }} aria-label="Stop recording">
                <Icon name="stop" size={28} />
              </button>
            )}
            {rec.state === "recorded" && rec.url && (
              <div className="stack-sm full">
                <audio controls src={rec.url} className="audio" />
                <button className="btn btn-ghost" onClick={rec.reset}>Record again</button>
              </div>
            )}
            <p className="muted small center">
              {rec.state === "idle" ? "Tap the microphone and speak naturally." : rec.state === "recording" ? "Recording… tap to stop." : "Listen back, then submit."}
            </p>
            {rec.error ? <p className="error-text">{rec.error}</p> : null}
          </section>
        ) : (
          <section className="card">
            <textarea rows={10} value={typed} onChange={(e) => setTyped(e.target.value)} placeholder="Type what you would say (min. 15 words)…" maxLength={12000} />
            <p className="muted small">Typed answers can't be scored for pronunciation.</p>
          </section>
        )}

        <button className="btn btn-primary" disabled={!canSubmit} onClick={submit}>
          <Icon name="zap" size={16} /> Get my feedback
        </button>
      </div>
    );
  }

  const list = prompts.filter((p) => p.part === part);
  return (
    <div className="stack fade-in">
      <PageHeader title="Speaking" subtitle="Record your answer and get examiner feedback" back />
      <Segmented<Part>
        value={part}
        onChange={setPart}
        options={[{ value: "part1", label: "Part 1" }, { value: "part2", label: "Part 2" }, { value: "part3", label: "Part 3" }]}
      />
      <p className="muted small">{PART_INFO[part]}</p>
      {list.map((p) => (
        <button key={p.id} className="card prompt-card" onClick={() => { haptic.tap(); setSelected(p); setPhase("answer"); }}>
          <div className="grow">
            <strong>{p.topic}</strong>
            <p className="muted small clamp">{p.cue_card ? p.cue_card.title : p.questions?.[0]}</p>
          </div>
          <Icon name="mic" />
        </button>
      ))}
    </div>
  );
}
