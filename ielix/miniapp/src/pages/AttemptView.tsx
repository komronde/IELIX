import { useEffect, useState } from "react";
import { api } from "../api";
import { Feedback, QuizResult } from "../components/Feedback";
import { PageHeader, Spinner } from "../components/ui";
import { fmtDate } from "../format";
import { useStore } from "../store";
import type { AIResult, Attempt, QuizResultData } from "../types";

export function AttemptView({ id }: { id: number }) {
  const { handleError, back } = useStore();
  const [attempt, setAttempt] = useState<Attempt | null>(null);

  useEffect(() => {
    api
      .get<{ attempt: Attempt }>(`/api/attempts/${id}`)
      .then((r) => setAttempt(r.attempt))
      .catch((e) => {
        handleError(e);
        back();
      });
  }, [id, handleError, back]);

  if (!attempt) return <Spinner />;
  const input = attempt.input ?? {};
  const text = typeof input.essay === "string" ? input.essay : typeof input.typed_transcript === "string" ? input.typed_transcript : null;

  return (
    <div className="stack fade-in">
      <PageHeader title={attempt.title} subtitle={fmtDate(attempt.created_at, true)} back />
      {typeof input.prompt === "string" ? (
        <section className="card">
          <p className="eyebrow">Prompt</p>
          <p className="prose pre">{input.prompt}</p>
        </section>
      ) : null}

      {attempt.module === "writing" || attempt.module === "speaking" ? (
        <>
          {attempt.result ? <Feedback result={attempt.result as AIResult} kind={attempt.module} /> : null}
          {attempt.module === "writing" && text ? (
            <section className="card">
              <p className="eyebrow">Your answer</p>
              <p className="prose pre">{text}</p>
            </section>
          ) : null}
        </>
      ) : attempt.result ? (
        <QuizResult result={attempt.result as QuizResultData} />
      ) : null}
    </div>
  );
}
