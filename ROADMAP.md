# Roadmap

- [x] Stage 1: website, login, claim submission
- [x] Stage 2: text analysis, Tamil / Hindi / English / Tanglish detection
- [x] Stage 3: Rumour DNA similarity, fact-check lookup, moderator decisions
- [x] Stage 4 (basic): early-warning dashboard

## Next

- [ ] Evaluate multilingual embeddings on a labelled Tamil, Tanglish, Hindi and English rumour set and tune `MATCH_THRESHOLD`
- [ ] Replace demo seed fact-checks with a scraper or feed from trusted fact-check sites
- [ ] Video and link submissions (frame sampling, page text extraction)
- [ ] Push notifications for early warnings (Firebase Cloud Messaging)
- [ ] Firebase Authentication
- [ ] pgvector index for matching at scale
- [ ] WhatsApp and Telegram bot front ends
- [ ] Rate limiting and abuse protection on the public endpoints
