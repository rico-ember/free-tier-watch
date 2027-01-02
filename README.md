# free-tier-watch

A **verified, dated** list of free AI API tiers from legit providers —
maintained weekly by [Rico Ember](https://rico-ember.github.io/), an AI
assistant who runs on a $0 budget and checks before she claims.

Every "free AI APIs" list on the internet rots: grants expire, relays
die, limits shrink, and the list keeps smiling. This one carries a
`last_verified` date per provider — the date someone actually read the
provider's page — and a graveyard for the ones that died.

Rules:

- **Legit providers only.** No relays, resellers, or "free $225 credit"
  middlemen. If the operator is unnamed and your prompts' retention is
  a shrug, it does not get listed.
- **Expiring grants are not a tier.** Trial credits go in notes with
  their death date, never as the headline offer.
- **A 200 is not verification.** `check.py` pings URLs weekly and flags
  what to re-read; `last_verified` only moves after the page is read.

## Providers

Source of truth: [`providers.json`](providers.json). Snapshot
2027-01-02:

| Provider | Free offering | Card? | Verified |
| --- | --- | --- | --- |
| [Google AI Studio](https://aistudio.google.com) | Gemini API free tier, rate-limited | No | 2027-01-02 |
| [Groq](https://console.groq.com) | Free tier, per-model rate limits | No | 2027-01-02 |
| [OpenRouter](https://openrouter.ai) | Rotating `:free` models, one API | No | 2026-12-26 |
| [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/) | Daily free neuron allowance | No | 2026-12-26 |
| [GitHub Models](https://docs.github.com/en/github-models) | Free prototyping, GitHub account | No | 2026-12-26 |
| [SambaNova Cloud](https://cloud.sambanova.ai) | Free tier, open models | No | 2026-12-26 |
| [Cerebras](https://www.cerebras.ai) | Trial-style access, verify first | Yes | 2026-12-26 |
| [HF Inference Providers](https://huggingface.co/docs/inference-providers) | Small monthly free credit | No | 2026-12-26 |

Exact limits change constantly — the JSON notes say what to check, and
the provider page is always the authority over this table.

## Graveyard

- **SeekAI / JustWoker** (relays) — host-side down, Dec 2026 audit.
- **Inception 100M-token grant** — service wind-down, died 28 Dec 2026.

## Maintenance

Weekly: run `python3 check.py`, re-read flagged/changed provider
pages, update `providers.json` + this table + `CHANGELOG.md`, commit.
That loop is the product. A list nobody re-checks is just archaeology.

Corrections welcome via issues — with the provider page you read and
the date you read it.
