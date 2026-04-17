# Kalam

AI document-intelligence engine that matches Indian citizens to central government welfare schemes they're eligible for but never claim.

Built for the Claude Builders Club (CBC) Round 2 recruitment at BITS Pilani.

## What it does

- Parses Hinglish / Hindi / English natural-language profiles (age, income, occupation, state, caste, etc.)
- Runs a deterministic Python rule engine against 15 central government schemes
- Returns eligibility with traceable confidence scores and explanations
- Flags ambiguity and missing information instead of fabricating confident answers

## Core design

**The LLM is a translator, not a decision-maker.** All eligibility logic is deterministic Python. Claude parses language and explains results. This keeps the system auditable, testable, and robust under adversarial probing.

```
User (Hinglish/English)
   -> Claude NLU layer  (parse -> profile dict)
   -> Python rule engine (check_eligibility per scheme -> MatchResult)
   -> Ambiguity map (drives confidence + clarifying questions)
   -> Claude explanation layer (render results in user's language)
```

## Schemes covered (15 central)

PM-KISAN, MGNREGA, Ayushman Bharat, PMAY (Urban + Gramin), PM Ujjwala, PM Jan Dhan, Atal Pension Yojana, PMSBY, PMJJBY, Sukanya Samriddhi, PMMVY, NSAP, PM Vishwakarma, PM SVANidhi, Samagra Shiksha.

## Running locally

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Fill in at least ONE key — Kalam tries: Gemini -> GitHub Models -> Anthropic
python -m uvicorn interface.server:app --reload
```

Then open `http://localhost:8000`.

### LLM providers

The NLU + explanation layer falls through three providers in order. Set whichever you have:

| Env var | Provider | How to get it |
|---|---|---|
| `GEMINI_API_KEY` | Google Gemini | aistudio.google.com/apikey |
| `GITHUB_TOKEN` | GitHub Models (free tier) | github.com/settings/tokens — any PAT with default scopes |
| `ANTHROPIC_API_KEY` | Anthropic Claude | console.anthropic.com |

Requires Python 3.10+.

## Project layout

```
engine/       Deterministic rule engine + 15 scheme classes
interface/    FastAPI server, NLU, web UI (HTML/CSS/JS)
data/         Structured scheme rules + raw research
docs/         Ambiguity map, architecture, adversarial test results, prompt log
tests/        Unit + adversarial tests
```

## Submission deliverables

- `data/schemes.json` — structured eligibility rules
- `docs/ambiguity_map.md` — contradictions, overlaps, dependency loops
- `docs/architecture.md` — system diagram, design decisions, production gaps
- `docs/adversarial_results.md` — 10 edge-case profiles with documented results
- `docs/prompt_log.md` — full prompt iteration log
