import { useEffect, useMemo, useState } from "react";
import { api } from "../api";
import { PromptChart } from "../components/Charts";
import { Feedback } from "../components/Feedback";
import { Icon } from "../components/Icon";
import { AiLoading, PageHeader, Segmented, Spinner } from "../components/ui";
import { countWords, fmtClock } from "../format";
import { useElapsed } from "../hooks";
import { useStore } from "../store";
import { haptic } from "../telegram";
import type { AIResult, Access, Attempt, WritingPrompt } from "../types";

type Task = "task1" | "task2";
type Phase = "pick" | "write" | "loading" | "result";
const MIN_REQUIRED = 50;
const TARGET: Record<Task, { words: number; minutes: number }> = {
  task1: { words: 150, minutes: 20 },
  task2: { words: 250, minutes: 40 },
};

export function WritingPage() {
  const { me, handleError, setAccess } = useStore();
  const [prompts, setPrompts] = useState<WritingPrompt[] | null>(null);
  const [task, setTask] = useState<Task>("task2");
  const [selected, setSelected] = useState<WritingPrompt | "custom" | null>(null);
  const [custom, setCustom] = useState("");
  const [essay, setEssay] = useState("");
  const [phase, setPhase] = useState<Phase>("pick");
  const [attempt, setAttempt] = useState<Attempt | null>(null);
  const seconds = useElapsed(phase === "write");

  useEffect(() => {
    api.get<{ prompts: WritingPrompt[] }>("/api/writing/prompts").then((r) => setPrompts(r.prompts)).catch(handleError);
  }, [handleError]);

  const examType = me?.user.exam_type ?? "academic";
  const list = useMemo(
    () => (prompts ?? []).filter((p) => p.task === task && (p.exam_type === "both" || p.exam_type === examType)),
    [prompts, task, examType],
  );

  const draftKey = selected === null ? "" : `ielix:draft:${selected === "custom" ? `custom-${task}` : selected.id}`;
  const words = countWords(essay);
  const target = TARGET[task];

  const choose = (p: WritingPrompt | "custom") => {
    haptic.tap();
    setSelected(p);
    const key = `ielix:draft:${p === "custom" ? `custom-${task}` : p.id}`;
    setEssay(localStorage.getItem(key) ?? "");
    setPhase("write");
  };

  useEffect(() => {
    if (draftKey && phase === "write") localStorage.setItem(draftKey, essay);
  }, [draftKey, essay, phase]);

  const promptText = selected === "custom" ? custom.trim() : selected?.prompt ?? "";

  const submit = async () => {
    if (!selected) return;
    setPhase("loading");
    try {
      const r = await api.post<{ attempt: Attempt; access: Access }>("/api/writing/evaluate", {
        task,
        prompt_id: selected === "custom" ? null : selected.id,
        custom_prompt: selected === "custom" ? custom.trim() : null,
        essay,
      });
      setAttempt(r.attempt);
      setAccess(r.access);
      localStorage.removeItem(draftKey);
      haptic.success();
      setPhase("result");
    } catch (e) {
      handleError(e);
      setPhase("write");
    }
  };

  const restart = () => {
    setPhase("pick");
    setSelected(null);
    setEssay("");
    setAttempt(null);
  };

  if (prompts === null) return <Spinner label="Loading prompts…" />;

  if (phase === "loading") {
    return (
      <AiLoading
        lines={[
          "Reading your response carefully…",
          "Scoring Task Achievement / Response…",
          "Checking coherence and cohesion…",
          "Reviewing vocabulary and grammar…",
          "Preparing your personalised feedback…",
        ]}
      />
    );
  }

  if (phase === "result" && attempt?.result) {
    return (
      <div className="stack">
        <PageHeader title="Writing result" subtitle={attempt.title} back />
        <Feedback result={attempt.result as AIResult} kind="writing" />
        <button className="btn btn-primary" onClick={restart}>Practise another prompt</button>
      </div>
    );
  }

  if (phase === "write" && selected) {
    const ready = words >= MIN_REQUIRED && (selected !== "custom" || custom.trim().length >= 20);
    const chart = selected !== "custom" ? selected.chart : null;
    return (
      <div className="stack fade-in">
        <PageHeader title={task === "task1" ? "Writing Task 1" : "Writing Task 2"} back />
        <section className="card">
          <div className="row between">
            <span className="chip"><Icon name="clock" size={14} /> {fmtClock(seconds)} / {target.minutes}:00</span>
            <button className="btn-link" onClick={() => setPhase("pick")}>Change prompt</button>
          </div>
          {selected === "custom" ? (
            <label className="field" style={{ marginTop: 12 }}>
              <span>Your task prompt</span>
              <textarea rows={4} value={custom} onChange={(e) => setCustom(e.target.value)} maxLength={1500} placeholder="Paste the exam question here…" />
            </label>
          ) : (
            <p className="prose" style={{ marginTop: 12 }}>{promptText}</p>
          )}
          {chart ? <PromptChart chart={chart} /> : null}
        </section>

        <section className="card">
          <textarea
            className="essay"
            rows={14}
            value={essay}
            onChange={(e) => setEssay(e.target.value)}
            placeholder="Start writing your answer here…"
            spellCheck
          />
          <div className="row between">
            <span className={`chip ${words >= target.words ? "good" : ""}`}>{words} / {target.words}+ words</span>
            {words < MIN_REQUIRED ? <span className="muted small">Min {MIN_REQUIRED} words to evaluate</span> : null}
          </div>
        </section>
        <button className="btn btn-primary" disabled={!ready} onClick={submit}>
          <Icon name="zap" size={16} /> Evaluate my writing
        </button>
      </div>
    );
  }

  return (
    <div className="stack fade-in">
      <PageHeader title="Writing" subtitle="Choose a task and a prompt" back />
      <Segmented<Task>
        value={task}
        onChange={setTask}
        options={[{ value: "task1", label: "Task 1" }, { value: "task2", label: "Task 2" }]}
      />
      <p className="muted small">
        {task === "task1"
          ? examType === "academic"
            ? "Describe a chart in at least 150 words (20 min)."
            : "Write a letter in at least 150 words (20 min)."
          : "Write an essay in at least 250 words (40 min)."}
      </p>
      {list.map((p) => (
        <button key={p.id} className="card prompt-card" onClick={() => choose(p)}>
          <div className="grow">
            <strong>{p.title}</strong>
            <p className="muted small clamp">{p.prompt}</p>
          </div>
          <Icon name="chevron" />
        </button>
      ))}
      <button className="card prompt-card dashed" onClick={() => choose("custom")}>
        <div className="grow">
          <strong>Use your own prompt</strong>
          <p className="muted small">Paste any {task === "task1" ? "Task 1" : "Task 2"} question from your coursebook</p>
        </div>
        <Icon name="pen" />
      </button>
    </div>
  );
}
