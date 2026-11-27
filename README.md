# RumourShield AI

**Don't forward the rumour. Verify before you share.**

An AI-powered, multilingual rumour detection, verification and early-warning system built for Smart India Hackathon 2026. Users submit a forwarded message or screenshot; the system finds similar claims, checks trusted sources and returns one of three verdicts: **False**, **Verified** or **Unverified**. It never calls a claim false without supporting evidence.

## Features

| Module | What it does |
|---|---|
| Multilingual detection | Tamil, Hindi, English and Tanglish (Tamil in English letters) |
| Rumour DNA | Recognises the same claim even when the wording changes |
| Source verification | Looks up published fact-checks (Google Fact Check Tools API) |
| Image verification | OCR on screenshots and perceptual hashing to spot reused images (optional extras) |
| Spread monitoring | Counts reports per claim by hour |
| Early warning | Flags unverified claims whose reports are rising fast |
| Moderation dashboard | Moderators review the queue and record a verdict with a reason |

## Project layout

```
backend/    FastAPI service, SQLAlchemy models, tests
frontend/   React + Vite web app
docs/       Architecture and roadmap
```

## Quick start (development)

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export SEED_DEMO=true ADMIN_EMAILS=you@example.com   # Windows PowerShell: $env:SEED_DEMO="true"; $env:ADMIN_EMAILS="you@example.com"
uvicorn app.main:app --reload                        # http://localhost:8000/docs
pytest -q
```

`SEED_DEMO=true` adds sample report traffic so the early-warning dashboard has data.

### Frontend

```bash
cd frontend
npm install
npm run dev                                          # http://localhost:5173 (proxies /api to :8000)
```

### Docker (PostgreSQL + backend + frontend)

```bash
cp .env.example .env
docker compose up --build                            # app at http://localhost:8080
```

## Optional AI extras

```bash
pip install -r backend/requirements-ai.txt           # sentence-transformers, OCR, image hashing
# also install the Tesseract binary with Tamil and Hindi data (tesseract-ocr-tam, tesseract-ocr-hin)
export USE_TRANSFORMERS=true                         # cross-language Rumour DNA
```

Without the extras, matching works within one language and image checks return HTTP 501.

## Moderator access

Set `ADMIN_EMAILS=you@example.com` (environment variable, or `.env` when using Docker), then register with that email. A **Moderation** tab appears after sign-in.

## API

| Method | Path | Notes |
|---|---|---|
| POST | `/api/claims/check` | `{text, platform, language}` returns verdict, evidence, variants |
| POST | `/api/claims/check-image` | multipart `file`, `platform` |
| GET | `/api/claims/trending` | claims with report counts, hourly trend, early-warning flag |
| GET | `/api/claims/stats` | dashboard numbers |
| POST | `/api/auth/register`, `/api/auth/login` | returns a JWT |
| GET | `/api/admin/queue` | moderators only |
| POST | `/api/admin/claims/{id}/verdict` | moderators only; needs a summary or existing evidence |

Interactive docs: `http://localhost:8000/docs`.

## Verdict policy

- **False / Verified**: only from agreeing published fact-checks, a seeded fact-check, or a moderator decision with a reason.
- **Unverified**: everything else. Unfamiliar claims are queued for review, never auto-labelled fake.

## Known limitations

- Seed fact-checks in `backend/app/data/seed_factchecks.json` are demo data; replace them with real sources.
- The default matcher handles rewordings in the same language; use the transformer extra for translations.
- Authentication is JWT-based; Firebase Auth and push notifications are on the roadmap.
- Not security-hardened (no rate limiting yet). Do not expose publicly without adding it.

See `docs/ARCHITECTURE.md` and `docs/ROADMAP.md`. Licence: MIT.
