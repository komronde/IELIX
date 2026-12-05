const modules = [
  { name: "Writing", text: "Task 1 & Task 2 graded on all four official criteria with corrections and model answers.", tone: "from-violet-500 to-pink-500" },
  { name: "Speaking", text: "Record answers in the Mini App; Gemini transcribes and scores fluency, vocabulary, grammar and pronunciation.", tone: "from-cyan-500 to-blue-500" },
  { name: "Reading", text: "Passages with True/False/Not Given, multiple choice and gap-fill — graded server-side.", tone: "from-amber-500 to-orange-500" },
  { name: "Listening", text: "Gemini text-to-speech conversations with transcript review after submission.", tone: "from-emerald-500 to-teal-500" },
];

const plans = [
  { name: "Trial", price: "Free · 24 h · once", points: ["2 Writing, 2 Speaking", "3 Reading, 3 Listening"] },
  { name: "Start", price: "250 ⭐ / 30 days", points: ["8 Writing, 4 Speaking", "10 Reading, 10 Listening"] },
  { name: "Pro", price: "600 ⭐ / 30 days", points: ["30 Writing, 15 Speaking", "40 Reading, 40 Listening", "Band 8.5+ model answers"], featured: true },
  { name: "VIP", price: "1200 ⭐ / 30 days", points: ["100 Writing, 50 Speaking", "Unlimited Reading & Listening", "Strongest Gemini model"] },
];

const stack = [
  ["Bot", "Python · aiogram 3", "ielix/bot"],
  ["Mini App", "React · TypeScript · Vite", "ielix/miniapp"],
  ["API", "FastAPI · SQLAlchemy · asyncpg", "ielix/backend"],
  ["Data", "PostgreSQL 16", "docker-compose.yml"],
  ["AI", "Google Gemini (JSON, audio, TTS)", "services/gemini.py"],
  ["Payments", "Telegram Stars (XTR)", "services/payments.py"],
];

export default function HomePage() {
  return (
    <main className="relative overflow-hidden">
      <div className="pointer-events-none absolute -top-40 left-[-10%] h-[520px] w-[520px] rounded-full bg-violet-600/30 blur-[120px]" />
      <div className="pointer-events-none absolute -top-20 right-[-10%] h-[420px] w-[420px] rounded-full bg-sky-500/20 blur-[120px]" />

      <section className="relative mx-auto max-w-5xl px-6 pb-16 pt-20 text-center">
        <p className="mb-5 inline-block rounded-full border border-white/10 bg-white/5 px-4 py-1.5 text-xs font-semibold uppercase tracking-[0.18em] text-sky-300">
          IELTS · Telegram · Gemini AI
        </p>
        <h1 className="bg-gradient-to-r from-violet-400 via-sky-300 to-cyan-300 bg-clip-text text-6xl font-extrabold tracking-tight text-transparent sm:text-7xl">
          IELIX
        </h1>
        <p className="mx-auto mt-6 max-w-2xl text-lg text-slate-300">
          A complete IELTS preparation platform that lives inside Telegram: a bot, a premium Mini App and a secure FastAPI
          backend with server-side trial and subscription enforcement.
        </p>
        <p className="mx-auto mt-4 max-w-xl text-sm text-slate-400">
          The full source code is in the <code className="rounded bg-white/10 px-1.5 py-0.5">ielix/</code> folder. See{" "}
          <code className="rounded bg-white/10 px-1.5 py-0.5">ielix/README.md</code> for setup, deployment and the security model.
        </p>
      </section>

      <section className="relative mx-auto grid max-w-5xl gap-4 px-6 sm:grid-cols-2">
        {modules.map((m) => (
          <article key={m.name} className="rounded-3xl border border-white/10 bg-white/[0.04] p-6 backdrop-blur">
            <span className={`mb-4 inline-block h-10 w-10 rounded-2xl bg-gradient-to-br ${m.tone}`} />
            <h2 className="text-xl font-bold">{m.name}</h2>
            <p className="mt-2 text-sm text-slate-400">{m.text}</p>
          </article>
        ))}
      </section>

      <section className="relative mx-auto max-w-5xl px-6 py-16">
        <h2 className="mb-6 text-center text-2xl font-bold">Plans paid with Telegram Stars</h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {plans.map((p) => (
            <article
              key={p.name}
              className={`rounded-3xl border p-6 ${
                p.featured ? "border-violet-400/70 bg-violet-500/10 shadow-[0_12px_44px_rgba(124,92,255,0.3)]" : "border-white/10 bg-white/[0.04]"
              }`}
            >
              <h3 className="text-lg font-bold">{p.name}</h3>
              <p className="mt-1 text-sm font-semibold text-sky-300">{p.price}</p>
              <ul className="mt-4 space-y-2 text-sm text-slate-300">
                {p.points.map((pt) => (
                  <li key={pt}>✓ {pt}</li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </section>

      <section className="relative mx-auto max-w-5xl px-6 pb-24">
        <h2 className="mb-6 text-center text-2xl font-bold">Architecture</h2>
        <div className="overflow-hidden rounded-3xl border border-white/10 bg-white/[0.04]">
          {stack.map(([name, tech, where]) => (
            <div key={name} className="flex flex-wrap items-center justify-between gap-2 border-b border-white/5 px-6 py-4 last:border-b-0">
              <span className="font-semibold">{name}</span>
              <span className="text-sm text-slate-300">{tech}</span>
              <code className="text-xs text-slate-500">{where}</code>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
