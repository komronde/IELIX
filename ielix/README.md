# IELIX — AI IELTS preparation inside Telegram

IELIX is a production-oriented IELTS preparation platform made of three services and a PostgreSQL database:

| Service | Tech | Folder |
|---|---|---|
| Telegram bot | Python 3.12, **aiogram 3** | `bot/` |
| Telegram Mini App | **React 18 + TypeScript + Vite** | `miniapp/` |
| API | **FastAPI**, SQLAlchemy 2 (async), asyncpg | `backend/` |
| Database | **PostgreSQL 16** | `docker-compose.yml` |
| AI | **Google Gemini** (REST) — grading, audio understanding, text-to-speech | `backend/app/services/gemini.py` |

There is **no admin panel** by design.

## Features

- **Writing Task 1 & 2** — curated prompts (Academic Task 1 prompts include chart data rendered as SVG in the app; General Training letters; Task 2 essays) or your own prompt. Gemini grades the four official criteria, returns strengths, improvements, sentence-level corrections and (Pro/VIP) a Band 8.5+ model answer. Server-side word-count validation and prompt-injection hardening.
- **Speaking Parts 1–3** — record in the Mini App (MediaRecorder). The server normalises audio with ffmpeg and sends it to Gemini, which transcribes it and scores Fluency, Lexical Resource, Grammar and Pronunciation. Typed answers are supported as a fallback (pronunciation is then not scored, and the UI says so).
- **Reading** — passages with True/False/Not Given, multiple-choice and gap-fill questions. Graded **deterministically on the server**; answers never leave the server before submission; estimated band.
- **Listening** — audio is generated once per test with **Gemini TTS** (two-speaker conversations), cached on disk and served only to users with access. Full transcript and answer review after submission.
- **Registration & profile** — users are created automatically from verified Telegram data; onboarding collects name, exam type, target band, exam date and native language.
- **One-time 24-hour free trial** — can be started exactly once per account (row-locked; `trial_started_at` is never cleared).
- **Start / Pro / VIP subscriptions** paid with **Telegram Stars (XTR)**, from the bot (`/plans`) or the Mini App (`WebApp.openInvoice`).
- **My Progress & history** — overall/target band ring, band trend chart, per-module stats, 14-day activity, streak, and a paginated, filterable attempt history with full feedback replay.
- **Premium mobile-first UI** — dark/light themes following Telegram, safe-area aware, native Telegram back button, haptics.

## Plans and limits

Limits apply per access period (the trial window, or each 30-day plan period). Prices are in Stars and configurable via `.env`.

| | Trial (24 h, once) | Start | Pro | VIP |
|---|---|---|---|---|
| Writing evaluations | 2 | 8 | 30 | 100 |
| Speaking evaluations | 2 | 4 | 15 | 50 |
| Reading tests | 3 | 10 | 40 | unlimited |
| Listening tests | 3 | 10 | 40 | unlimited |
| Band 8.5+ model answers | – | – | ✔ | ✔ |
| Grading model | `GEMINI_MODEL` | `GEMINI_MODEL` | `GEMINI_MODEL` | `GEMINI_MODEL_VIP` |
| Default price (Stars / 30 days) | free | 250 | 600 | 1200 |

Change plan quotas in `backend/app/services/plans.py`.

Renewal rules: buying the **same plan** while it is active queues another 30 days after the current period (quota resets when the new period starts). Buying a **different plan** replaces the current one immediately (remaining days of the old plan are not carried over).

## Security model

- **Telegram initData verification** (`backend/app/security.py`): every API request carries `Authorization: tma <initData>`. The backend recomputes the HMAC-SHA256 (`WebAppData` key derived from the bot token), compares in constant time, rejects duplicate fields, stale (`INIT_DATA_MAX_AGE`) or future-dated `auth_date`, and malformed `user` data. There is no development bypass.
- **Server-side enforcement** (`backend/app/services/access.py`): trial window, subscription window and per-module quotas are evaluated on the server for every content or consumption request. Quota is reserved atomically under a per-user PostgreSQL advisory lock, so parallel requests cannot exceed a limit. Failed AI calls are marked `failed` and **do not** consume quota. The client only receives `402` codes (`trial_available`, `subscription_required`, `quota_exceeded`) and renders a paywall.
- **Payments**: the bot validates `pre_checkout_query` against the backend (known payload, same user, exact Stars amount, currency `XTR`). On `successful_payment` the backend activates the subscription **idempotently** (row lock + unique Telegram charge id). Internal endpoints are protected by `INTERNAL_API_KEY` (constant-time compare) and are **not** proxied by Caddy.
- Attempts are only readable by their owner; audio uploads are size-limited and re-encoded; the API docs endpoints are disabled; unhandled errors never leak internals.

## Project layout

```
ielix/
├── backend/            FastAPI app (app/main.py), models, routers, services, content banks, tests
├── bot/                aiogram 3 bot (polling) — /start /app /plans /status /paysupport + Stars payments
├── miniapp/            React + TypeScript + Vite Mini App (+ Caddyfile & Dockerfile for production)
├── docker-compose.yml  db + backend + bot + web (Caddy with automatic HTTPS)
└── .env.example
```

## Quick start (Docker, production-style)

1. Create a bot with [@BotFather](https://t.me/BotFather) and copy the token. Telegram Stars payments need **no provider token** and no extra activation.
2. Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).
3. Point a DNS record (e.g. `ielix.example.com`) at your server; ports 80/443 must be reachable.
4. Configure and launch:
   ```bash
   cd ielix
   cp .env.example .env      # fill BOT_TOKEN, INTERNAL_API_KEY, GEMINI_API_KEY, POSTGRES_PASSWORD, DOMAIN, MINIAPP_URL
   docker compose up -d --build
   docker compose logs -f bot backend
   ```
5. In @BotFather: `/mybots → your bot → Bot Settings → Menu Button` (the bot also sets the menu button itself on startup) and optionally `/newapp` to register the Mini App with a direct link pointing at `MINIAPP_URL`.
6. Open your bot in Telegram and send `/start`.

Database tables are created automatically on backend start-up (`create_all`, guarded by an advisory lock for multi-worker safety). For long-lived deployments that need schema evolution, introduce Alembic migrations before changing models.

## Local development

```bash
# 1) PostgreSQL
docker run -d --name ielix-db -e POSTGRES_USER=ielix -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=ielix -p 5432:5432 postgres:16-alpine

# 2) Backend (requires ffmpeg on PATH for voice recordings / compressed audio)
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp ../.env.example ../.env   # edit values
uvicorn app.main:app --reload --port 8000
pytest                       # unit tests

# 3) Mini App (dev server proxies /api to :8000)
cd ../miniapp
npm install
npm run dev
# Telegram needs HTTPS: expose http://localhost:5173 with a tunnel (e.g. cloudflared / ngrok)
# and set MINIAPP_URL in .env to the tunnel URL.

# 4) Bot
cd ../bot
pip install -r requirements.txt
python main.py
```

The Mini App only works inside Telegram (it needs signed `initData`); opened in a normal browser it shows an "Open in Telegram" screen.

## Payment flow (Telegram Stars)

1. User picks a plan in the bot (`/plans`) or Mini App.
2. Backend creates a `pending` payment with a random payload and exact Stars price. Bot: `send_invoice(currency="XTR")`; Mini App: backend calls `createInvoiceLink`, app calls `WebApp.openInvoice`.
3. Telegram sends `pre_checkout_query` → bot → `POST /internal/payments/validate` → `answer_pre_checkout_query`.
4. Telegram sends `successful_payment` → bot → `POST /internal/payments/confirm` (retried with backoff, idempotent) → subscription created, user notified.
5. The Mini App polls `/api/me` until `paid_until` changes and shows the new plan.

Telegram requires bots that accept payments to answer `/paysupport` — it is implemented (set `SUPPORT_USERNAME`). Refunds are handled manually through the Bot API (`refundStarPayment`) using the charge id stored in the `payments` table.

## HTTP API (all `/api/*` routes require `Authorization: tma <initData>`)

| Method & path | Purpose |
|---|---|
| `GET /api/health` | Liveness + DB check (public) |
| `GET /api/me` | User, access state, usage, plans |
| `PUT /api/profile` | Save onboarding / profile |
| `POST /api/billing/trial` | Start the one-time free trial |
| `POST /api/billing/invoice` | Create a Stars invoice link for a plan |
| `GET /api/writing/prompts`, `POST /api/writing/evaluate` | Writing |
| `GET /api/speaking/prompts`, `POST /api/speaking/evaluate` (multipart) | Speaking |
| `GET /api/{reading\|listening}/tests[/{id}]`, `POST …/{id}/submit` | Reading & Listening |
| `GET /api/listening/tests/{id}/audio` | Gemini-TTS audio (cached) |
| `GET /api/progress`, `GET /api/attempts`, `GET /api/attempts/{id}` | Progress & history |
| `/internal/*` | Bot ↔ backend only (`X-Internal-Key`) |

## Extending content

Practice content lives in `backend/app/content/` (`writing.py`, `speaking.py`, `reading.py`, `listening.py`). Add entries following the existing structure; reading/listening answers are graded server-side and may list several accepted spellings for gap-fill questions.

## Honest notes

- Band scores from Gemini and the quiz band conversion are **estimates** for practice, not official IELTS results.
- Listening audio is synthetic speech generated by Gemini TTS; the first request for a test can take up to a minute while it is generated and cached (`audio` Docker volume).
- Gemini model names (`GEMINI_MODEL`, `GEMINI_MODEL_VIP`, `GEMINI_TTS_MODEL`) are configurable because Google revises its model line-up; use any model that supports JSON output / audio input / TTS respectively.
- The bot uses long polling, so it needs no public webhook endpoint. Run a single bot instance.
