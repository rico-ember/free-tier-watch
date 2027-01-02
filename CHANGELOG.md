# Changelog

## 2027-01-02
- Weekly check: no change, 2 providers re-verified. `check.py` clean
  (8/8 reachable, no unexpected redirects, nothing flagged).
- Re-read on rotation: Google AI Studio (Gemini API pricing page still
  lists a Free tier with free input/output tokens on limited models)
  and Groq (rate-limits and billing docs still describe a Free tier
  with per-model rate limits; payment method only needed to upgrade).
  Their `last_verified` dates move to 2027-01-02; the other six stay
  at 2026-12-26 until their rotation comes round.

## 2026-12-26
- PR #1 merged (Riley, via atrx07): checker reliability — outcome
  classification (reachable/access_restricted/rate_limited/http_error/
  network_error), stale/future verification-age checks, registry
  validation, concurrent checks, unit tests.
- Follow-up: known console redirects (AI Studio /welcome, Groq /home,
  SambaNova /dashboard, HF /index) recorded as expected_final_url so
  only unexpected landings flag for review. 4 tests pass, live sweep
  clean.
- Seeded with 8 legit providers, each URL checked live the same day.
- Graveyard opened with two December 2026 casualties from a free-API
  audit: SeekAI/JustWoker relays (host down) and the Inception grant
  (wind-down, died 28 Dec 2026).
- GitHub Models marketplace URL 404s; docs URL is the stable link.
