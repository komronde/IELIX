import { useEffect, useRef, useState } from "react";
import { api } from "../api";
import { QuizResult } from "../components/Feedback";
import { Icon } from "../components/Icon";
import { AiLoading, ModuleBadge, PageHeader, Spinner } from "../components/ui";
import { fmtClock, MODULE_META } from "../format";
import { useElapsed } from "../hooks";
import { useStore } from "../store";
import { haptic } from "../telegram";
import type { Access, Attempt, QuizQuestion, QuizResultData, QuizTest, QuizTestSummary } from "../types";

type Mod = "reading" | "listening";

function QuestionCard({ q, index, value, onChange }: { q: QuizQuestion; index: number; value: string; onChange: (v: string) => void }) {
  return (
    <div className="card question">
      <p><b>{index + 1}.</b> {q.text.replace("___", "_____")}</p>
      {q.type === "tfng" && (
        <div className="choice-row">
          {["TRUE", "FALSE", "NOT GIVEN"].map((o) => (
            <button key={o} className={`choice ${value === o ? "active" : ""}`} onClick={() => { haptic.select(); onChange(o); }}>{o}</button>
          ))}
        </div>
      )}
      {q.type === "mcq" && (
        <div className="stack-sm">
          {q.options?.map((o) => (
            <button key={o} className={`choice block ${value === o.charAt(0) ? "active" : ""}`} onClick={() => { haptic.select(); onChange(o.charAt(0)); }}>{o}</button>
          ))}
        </div>
      )}
      {q.type === "gap" && (
        <input value={value} onChange={(e) => onChange(e.target.value)} placeholder="Type your answer" maxLength={60} autoCapitalize="off" autoCorrect="off" />
      )}
    </div>
  );
}

function ListeningAudio({ testId }: { testId: string }) {
  const { handleError } = useStore();
  const [url, setUrl] = useState<string | null>(null);
  const [failed, setFailed] = useState(false);
  const urlRef = useRef<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .blob(`/api/listening/tests/${testId}/audio`)
      .then((b) => {
        if (cancelled) return;
        urlRef.current = URL.createObjectURL(b);
        setUrl(urlRef.current);
      })
      .catch((e) => {
        if (cancelled) return;
        setFailed(true);
        handleError(e);
      });
    return () => {
      cancelled = true;
      if (urlRef.current) URL.revokeObjectURL(urlRef.current);
    };
  }, [testId, handleError]);

  return (
    <section className="card audio-card">
      <div className="row"><Icon name="headphones" size={18} /><strong>Recording</strong></div>
      {url ? (
        <audio controls src={url} className="audio" preload="auto" />
      ) : failed ? (
        <p className="error-text">The audio could not be prepared. Go back and open the test again.</p>
      ) : (
        <Spinner label="Preparing the recording with Gemini… this can take up to a minute the first time." />
      )}
    </section>
  );
}

export function QuizPage({ module }: { module: Mod }) {
  const { handleError, setAccess } = useStore();
  const meta = MODULE_META[module];
  const [tests, setTests] = useState<QuizTestSummary[] | null>(null);
  const [test, setTest] = useState<QuizTest | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [phase, setPhase] = useState<"list" | "test" | "submitting" | "result">("list");
  const [attempt, setAttempt] = useState<Attempt | null>(null);
  const [opening, setOpening] = useState<string | null>(null);
  const seconds = useElapsed(phase === "test");

  useEffect(() => {
    api.get<{ tests: QuizTestSummary[] }>(`/api/${module}/tests`).then((r) => setTests(r.tests)).catch(handleError);
  }, [module, handleError]);

  const open = async (id: string) => {
    setOpening(id);
    try {
      setTest(await api.get<QuizTest>(`/api/${module}/tests/${id}`));
      setAnswers({});
      setPhase("test");
    } catch (e) {
      handleError(e);
    } finally {
      setOpening(null);
    }
  };

  const submit = async () => {
    if (!test) return;
    setPhase("submitting");
    try {
      const r = await api.post<{ attempt: Attempt; access: Access }>(`/api/${module}/tests/${test.id}/submit`, { answers });
      setAttempt(r.attempt);
      setAccess(r.access);
      haptic.success();
      setPhase("result");
    } catch (e) {
      handleError(e);
      setPhase("test");
    }
  };

  if (tests === null) return <Spinner label="Loading tests…" />;
  if (phase === "submitting") return <AiLoading lines={["Marking your answers…", "Calculating your band estimate…"]} />;

  if (phase === "result" && attempt?.result) {
    return (
      <div className="stack">
        <PageHeader title={`${meta.label} result`} subtitle={attempt.title} back />
        <QuizResult result={attempt.result as QuizResultData} />
        <button className="btn btn-primary" onClick={() => { setPhase("list"); setTest(null); setAttempt(null); }}>Back to tests</button>
      </div>
    );
  }

  if (phase === "test" && test) {
    const answered = test.questions.filter((q) => (answers[q.id] ?? "").trim() !== "").length;
    return (
      <div className="stack fade-in">
        <PageHeader title={test.title} subtitle={test.section ?? test.level} back />
        <div className="row between">
          <span className="chip"><Icon name="clock" size={14} /> {fmtClock(seconds)}{test.minutes ? ` / ${test.minutes}:00` : ""}</span>
          <button className="btn-link" onClick={() => setPhase("list")}>Leave test</button>
        </div>
        {module === "listening" ? <ListeningAudio testId={test.id} /> : null}
        {test.passage ? (
          <section className="card passage">
            {test.passage.map((p, i) => <p key={i} className="prose">{p}</p>)}
          </section>
        ) : null}
        <p className="muted small">{test.instructions}</p>
        {test.questions.map((q, i) => (
          <QuestionCard key={q.id} q={q} index={i} value={answers[q.id] ?? ""} onChange={(v) => setAnswers((a) => ({ ...a, [q.id]: v }))} />
        ))}
        <button className="btn btn-primary" onClick={submit}>Submit · {answered}/{test.questions.length} answered</button>
      </div>
    );
  }

  return (
    <div className="stack fade-in">
      <PageHeader title={meta.label} subtitle={meta.blurb} back />
      {tests.map((t) => (
        <button key={t.id} className={`card prompt-card tone-${meta.tone}`} onClick={() => open(t.id)} disabled={opening !== null}>
          <ModuleBadge module={module} size={44} />
          <div className="grow">
            <strong>{t.title}</strong>
            <p className="muted small">{t.section ?? t.level} · {t.questions} questions{t.minutes ? ` · ${t.minutes} min` : ""}</p>
          </div>
          {opening === t.id ? <div className="spinner sm" /> : <Icon name="chevron" />}
        </button>
      ))}
    </div>
  );
}
