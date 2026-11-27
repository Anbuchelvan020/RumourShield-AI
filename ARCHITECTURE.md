# Architecture

```
React (Vite)  ->  FastAPI  ->  SQL database (SQLite for dev, PostgreSQL in Docker)
                    |-> language detection (Tamil / Hindi / English / Tanglish)
                    |-> Rumour DNA matching (n-gram cosine, or multilingual sentence-transformers)
                    |-> Google Fact Check Tools API (optional)
                    |-> OCR + perceptual hash for images (optional extras)
                    |-> early-warning calculation
```

## Check flow (`POST /api/claims/check`)

1. Detect the language (or use the one the user picked).
2. **Rumour DNA:** compare the text with every stored report. If the best score is at least `MATCH_THRESHOLD`, the message joins that claim; otherwise a new claim is created.
3. **Source verification:** for claims with no decision and no evidence, query the Fact Check Tools API. A verdict is set only when all rated reviews agree; mixed or unclear ratings stay `unverified`.
4. Save the report (platform, language, similarity, time) so spread can be tracked.
5. Return verdict, evidence, matching variants and whether an early warning is active.

## Verdict rules

| Verdict | When |
|---|---|
| `false` | Fact-check API reviews agree it is false, a seeded fact-check says so, or a moderator marked it with a reason |
| `verified` | Same, in the other direction |
| `unverified` | Everything else, including claims no trusted source covers |

## Early warning

For each unverified claim, count real reports in the last `WARN_WINDOW_HOURS` and in the window before it. Flag it when the recent count is at least `WARN_MIN_REPORTS` and at least `WARN_GROWTH` times the previous count. Seed rows are excluded.

## Data model

- `claims`: one row per underlying rumour (title, verdict, summary, evidence, who decided).
- `reports`: one row per submission, linked to a claim. Many reports per claim form the Rumour DNA cluster.
- `users`: email, password hash, role (`user` or `moderator`).

## Known limits

- The default matcher compares character n-grams, so it catches rewordings within a language but not translations. Set `USE_TRANSFORMERS=true` for cross-language matching (Tamil to English and so on).
- Matching scans all reports in Python. For large volumes, store embeddings and use pgvector or a vector index.
- Seed fact-checks are demo data. Replace them with real entries from PIB Fact Check and other trusted sources.
- Authentication is email and password with JWT. Firebase Auth can replace it by verifying Firebase ID tokens in `app/auth.py`.
