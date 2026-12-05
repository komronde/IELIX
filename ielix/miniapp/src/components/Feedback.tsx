import { useState } from "react";
import { bandTone, fmtBand } from "../format";
import type { AIResult, QuizResultData } from "../types";
import { BandRing } from "./Charts";
import { Icon } from "./Icon";

export function Feedback({ result, kind }: { result: AIResult; kind: "writing" | "speaking" }) {
  const [showModel, setShowModel] = useState(false);
  const [showTranscript, setShowTranscript] = useState(false);

  return (
    <div className="stack fade-in">
      <section className="card hero-result">
        <BandRing band={result.overall_band} size={132} label="Overall" />
        <div>
          <p className="eyebrow">Estimated band</p>
          <p className="summary">{result.summary}</p>
          {result.word_count ? <span className="chip">{result.word_count} words</span> : null}
          {kind === "speaking" && result.pronunciation_assessed === false ? (
            <span className="chip warn">Typed answer · pronunciation not scored</span>
          ) : null}
        </div>
      </section>

      <section className="card">
        <h3 className="section-title">Criteria</h3>
        <div className="stack-sm">
          {result.criteria.map((c) => (
            <div key={c.key} className="criterion">
              <div className="criterion-head">
                <span>{c.name}</span>
                <strong className={`band-${bandTone(c.band)}`}>{fmtBand(c.band)}</strong>
              </div>
              <div className="bar-track"><div className={`bar-fill fill-${bandTone(c.band)}`} style={{ width: `${(c.band / 9) * 100}%` }} /></div>
              <p className="muted small">{c.comment}</p>
            </div>
          ))}
        </div>
      </section>

      {result.strengths.length > 0 && (
        <section className="card">
          <h3 className="section-title"><Icon name="check" size={16} /> Strengths</h3>
          <ul className="bullets good">{result.strengths.map((s, i) => <li key={i}>{s}</li>)}</ul>
        </section>
      )}

      {result.improvements.length > 0 && (
        <section className="card">
          <h3 className="section-title"><Icon name="zap" size={16} /> How to improve</h3>
          <ul className="bullets">{result.improvements.map((s, i) => <li key={i}>{s}</li>)}</ul>
        </section>
      )}

      {result.corrections.length > 0 && (
        <section className="card">
          <h3 className="section-title">Corrections</h3>
          <div className="stack-sm">
            {result.corrections.map((c, i) => (
              <div key={i} className="correction">
                <p className="before">{c.original}</p>
                <p className="after">{c.improved}</p>
                {c.explanation ? <p className="muted small">{c.explanation}</p> : null}
              </div>
            ))}
          </div>
        </section>
      )}

      {kind === "speaking" && result.transcript ? (
        <section className="card">
          <button className="link-row" onClick={() => setShowTranscript((v) => !v)}>
            <span>Your transcript</span><Icon name="chevron" className={showTranscript ? "rot" : ""} />
          </button>
          {showTranscript ? <p className="prose">{result.transcript}</p> : null}
        </section>
      ) : null}

      {result.model_answer ? (
        <section className="card premium-card">
          <button className="link-row" onClick={() => setShowModel((v) => !v)}>
            <span><Icon name="crown" size={16} /> Band 8.5+ model answer</span>
            <Icon name="chevron" className={showModel ? "rot" : ""} />
          </button>
          {showModel ? <p className="prose">{result.model_answer}</p> : null}
        </section>
      ) : null}
    </div>
  );
}

export function QuizResult({ result }: { result: QuizResultData }) {
  const [showScript, setShowScript] = useState(false);
  return (
    <div className="stack fade-in">
      <section className="card hero-result">
        <BandRing band={result.overall_band} size={132} label="Est. band" />
        <div>
          <p className="eyebrow">Score</p>
          <p className="big-score">{result.correct}<span>/{result.total}</span></p>
          <p className="muted small">Band is estimated by scaling your score to a 40-question test.</p>
        </div>
      </section>

      <section className="card">
        <h3 className="section-title">Review</h3>
        <div className="stack-sm">
          {result.details.map((d, i) => (
            <div key={d.id} className={`review ${d.correct ? "ok" : "bad"}`}>
              <span className="review-icon"><Icon name={d.correct ? "check" : "x"} size={14} /></span>
              <div>
                <p><b>{i + 1}.</b> {d.text}</p>
                <p className="small">
                  Your answer: <b>{d.your_answer || "—"}</b>
                  {!d.correct ? <> · Correct: <b className="band-good">{d.correct_answer}</b></> : null}
                </p>
                {d.explanation ? <p className="muted small">{d.explanation}</p> : null}
              </div>
            </div>
          ))}
        </div>
      </section>

      {result.script ? (
        <section className="card">
          <button className="link-row" onClick={() => setShowScript((v) => !v)}>
            <span>Audio transcript</span><Icon name="chevron" className={showScript ? "rot" : ""} />
          </button>
          {showScript ? <p className="prose pre">{result.script}</p> : null}
        </section>
      ) : null}
    </div>
  );
}
