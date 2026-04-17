# CLAUDE.md — Kalam Project

## What This Is

An AI document intelligence engine for India's welfare system. Matches Indian citizens to government schemes they're eligible for but never claim. Built for the Claude Builders Club (CBC) Round 2 recruitment at BITS Pilani.

**Stakes are high. Every design decision must be defensible. Every output must be traceable.**

**There is a huge amount of money on the line — money that may be used for helping someone in need. Treat every piece of this project with that weight. No shortcuts, no half-measures. Nail it.**

## Evaluation Criteria

| Dimension | Weight | What wins |
|---|---|---|
| Depth of Work | 30% | Can't be reproduced with one prompt. Ambiguity map is the primary depth signal. |
| AI Fluency (Prompt Log) | 25% | Iterative prompt chains showing hypothesis -> attack -> revision. Zero failures = red flag. Auto-DQ without prompt log. |
| Clarity of Thought | 25% | Every decision traceable to evidence. Visible reasoning, not just conclusions. |
| Presentation | 20% | Clean, navigable, evaluator-friendly. System diagram, structured outputs. |

**Live adversarial testing:** Evaluators will feed edge-case profiles into the engine. The system MUST flag ambiguity rather than fabricate confident answers. Confident wrong answers are worse than "I don't know."

**Failure documentation is mandatory.** Zero documented failures = automatic red flag. Show what broke, why, and how you addressed it (or why it's unfixable).

## Submission Checklist (missing any = DQ)

- [ ] Structured eligibility rules for 15+ central government schemes
- [ ] Ambiguity map documenting contradictions and overlaps across schemes
- [ ] Working matching engine with explainable confidence scores
- [ ] 10 adversarial edge-case profiles with documented results
- [ ] Conversational interface supporting Hinglish natural language input
- [ ] Architecture document (system diagram, 3 key decisions with rejected alternatives, 2 critical production gaps)
- [ ] Complete prompt log with rejections and reasoning

**Completeness beats depth on any single item.** Cover all 7 checkboxes first, then go deep.

## Architecture (Consensus from 8-agent stochastic analysis)

```
User (Hinglish / English)
        |
Claude Language Layer (I/O ONLY)
  - Parse user input -> structured profile dict
  - Generate clarifying questions for ambiguous slots
  - Explain results in user's language
  - NEVER in the decision path
        |
Python Rule Engine (deterministic)
  - SchemeClass.check_eligibility(profile) -> MatchResult
  - MatchResult: eligible (bool/enum), confidence (0-100),
    explanation (str), missing_fields (list), ambiguous_fields (list)
  - Confidence = f(field completeness, ambiguity weights)
  - Hard disqualifiers = instant 0
        |
Ambiguity Map (static reference)
  - Field-level classification per scheme (clear / ambiguous / missing)
  - Drives confidence weights
  - Drives clarifying question generation
        |
Scheme Data Store (JSON)
  - 15 central schemes from MyScheme.gov.in + official PDFs
  - Structured eligibility criteria + source quotes
  - Document requirements + prerequisite chains
```

**Core design principle:** The LLM is a translator, not a decision-maker. All eligibility logic is deterministic Python. This makes the system auditable, testable, and robust under adversarial probing.

## Build Plan (execute in this order)

### Phase 1: Data Foundation (15-20% of time)
- Extract eligibility criteria for 15 central schemes from MyScheme.gov.in + linked official PDFs
- **Do not stop at summary pages** — real eligibility lives in linked guidelines/PDFs
- Try MyScheme API (frontend network intercept) first; fall back to HTML scraping
- Store as structured JSON: `{scheme_id, name, ministry, eligibility_rules: [{field, operator, value, source_text}], benefits, documents, exclusions}`
- Preserve exact source language alongside parsed rules
- Start with 5 flagship: PM-KISAN, PMAY, MGNREGA, Ayushman Bharat, PM-SVANidhi
- Log every data ambiguity encountered — these feed Phase 2
- **Reference:** `data/scheme_research_raw.md` has pre-researched data for all 15 schemes (from stochastic-consensus research agent). Verify against official sources before using.

### Phase 2: Ambiguity Map (20% of time) — THE DIFFERENTIATOR
This single artifact covers 80% of the rubric (Depth + AI Fluency + Clarity).
- Classify every eligibility field across all 15 schemes: `clear` / `ambiguous` / `missing`
- Key ambiguities to map:
  - "Family unit" definition (varies scheme-by-scheme — nuclear vs joint, individual vs household)
  - Income thresholds (annual vs monthly, household vs individual, agricultural included/excluded)
  - BPL definition (no national standard — SECC 2011 vs state BPL lists vs self-declaration)
  - SECC 2011 staleness (15-year-old data, no re-survey done)
  - Urban-rural boundary cases (peri-urban administrative classification)
  - Age at application vs enrollment
  - Land ownership vs cultivation rights
  - Domicile vs residence vs work location
- **Document dependency loops:** Aadhaar -> ration card -> income proof -> PM-KISAN. Which documents require other documents.
- **Conflict matrix:** schemes with overlapping/contradictory eligibility criteria
- Output: `docs/ambiguity_map.md` with structured tables, not prose

### Phase 3: Matching Engine + Confidence Scoring (25% of time)
- Each scheme = Python class with `check_eligibility(profile) -> MatchResult`
- Three evaluation states per rule: PASS / FAIL / UNKNOWN
- Confidence formula: `(confirmed_rules / total_rules) * (1 - ambiguity_penalty)`
  - Hard disqualifiers (wrong gender, wrong state, income tax payer) = 0 immediately
  - Missing fields reduce confidence proportionally, weighted by criticality
  - Ambiguous fields (rule itself is vague) incur additional penalty from ambiguity map
  - Confidence < 60 = "insufficient data, need clarification"
  - Confidence 60-80 = "likely eligible, verify X"
  - Confidence > 80 = "eligible with high confidence"
- Every output must carry a trace: which rule fired, from which source, with what confidence
- Gap analysis: for "almost eligible" schemes, show exactly what's missing
- Document checklist: ordered by priority, noting prerequisite documents
- Application sequencing: some schemes are prerequisites for others (PMJDY -> everything with DBT)

### Phase 4: Conversational Interface (15% of time)
- Claude API with structured system prompt for Hinglish -> profile extraction
- Slot-filling conversation: ask for missing fields iteratively
- When input is ambiguous ("main kisan hoon"), ask clarifying questions — never guess
- Few-shot Hinglish examples in system prompt for common patterns
- Handle: incomplete answers, contradictory answers, users who don't know their eligibility
- Output: ranked schemes with confidence, explanation per scheme, "what you'd need to confirm"
- CLI is sufficient — don't over-invest in UI polish

### Phase 5: Adversarial Testing (15% of time)
Design 10 profiles that stress-test specific failure modes:
1. Widow who recently remarried (breaks widow pension rules)
2. Farmer who leases land, doesn't own (PM-KISAN ownership requirement)
3. Person with Aadhaar but no bank account (breaks DBT prerequisite chain)
4. Income at exact threshold boundary (+-500 rupees)
5. Migrant worker with two state domiciles (geographic ambiguity)
6. OBC applicant from creamy layer (caste + income intersection)
7. Disabled person without official PWD certificate (document-reality gap)
8. Urban slum dweller applying for rural scheme (urban-rural boundary)
9. Person who aged into a scheme mid-enrollment-window (temporal eligibility)
10. GST-registered small trader claiming BPL benefit (contradictory status signals)

For each: document input, expected behavior, actual behavior, root cause, fix applied (or why unfixable). **Do not fix all failures** — some should remain as documented known limitations.

### Phase 6: Architecture Doc + Prompt Log (10% of time)
- System diagram (Mermaid or ASCII)
- 3 key technical decisions with rejected alternatives:
  1. Rule engine vs ML classifier — rejected ML (no labeled training data, unexplainable, fails audit)
  2. Claude-as-matcher vs Claude-as-NLU-only — rejected matcher (hallucination risk on eligibility)
  3. JSON flat rules vs DSL/database — rejected DB (overkill at 15-scheme scale, JSON is auditable)
- 2 critical production-readiness gaps:
  1. State-level scheme variation not modeled (central only)
  2. No real-time scheme update mechanism (rules are point-in-time snapshots)
- Prompt log: structured as hypothesis -> output -> critique -> revision. Start logging from first prompt.

## The 15 Schemes (central government only)

| # | Scheme | Ministry | Why included |
|---|---|---|---|
| 1 | PM-KISAN | Agriculture | Flagship farmer scheme, land ownership ambiguity |
| 2 | MGNREGA | Rural Development | Universal rural employment, no income gate |
| 3 | Ayushman Bharat (PMJAY) | Health | SECC-based, staleness problem |
| 4 | PMAY (Urban + Gramin) | Housing | Income slabs, urban-rural boundary |
| 5 | PM Ujjwala Yojana | Petroleum | BPL + gender gate, expanded categories |
| 6 | PM Jan Dhan Yojana | Finance | Universal, prerequisite for DBT schemes |
| 7 | Atal Pension Yojana | Finance/PFRDA | Age + income tax gate, informal sector |
| 8 | PM Suraksha Bima Yojana | Finance | Near-universal, premium-based |
| 9 | PM Jeevan Jyoti Bima Yojana | Finance | Life cover, age gate |
| 10 | Sukanya Samriddhi Yojana | Finance | Girl child, family cap |
| 11 | PM Matru Vandana Yojana | WCD | Gender + child + income + category gates |
| 12 | NSAP (IGNOAPS/IGNWPS/IGNDPS) | Rural Development | BPL + age/widow/disability sub-schemes |
| 13 | PM Vishwakarma | MSME | Occupation-based, 18 trades |
| 14 | PM SVANidhi | Housing & Urban | Street vendors, micro-credit |
| 15 | Samagra Shiksha Abhiyan | Education | Institutional/supply-side, different model |

## Key Data Sources

- **MyScheme.gov.in** — primary scheme database (700+ central schemes). Descriptions are marketing summaries; real eligibility in linked PDFs.
- **Official ministry portals** — pmkisan.gov.in, pmjay.gov.in, pmaymis.gov.in, etc.
- **Haqdarshak** — closest existing competitor. Uses human navigators + app. Gap is explainability.
- **Jan Samarth Portal** — government's own loan-scheme matcher. Boolean only.

## Project Structure

```
kalam/
  CLAUDE.md                     # This file
  consensus_build_plan.md       # Stochastic consensus output (8 agents)
  data/
    schemes.json                # Structured eligibility rules (Phase 1 output)
    scheme_research_raw.md      # Pre-researched raw scheme data
  docs/
    ambiguity_map.md            # Contradictions, overlaps, dependency loops (Phase 2)
    architecture.md             # System diagram, decisions, production gaps (Phase 6)
    adversarial_results.md      # 10 edge-case profiles + results (Phase 5)
    prompt_log.md               # Full prompt log with rejections (ongoing)
  engine/
    models.py                   # Profile, MatchResult, SchemeRule dataclasses
    schemes/                    # One file per scheme (pm_kisan.py, mgnrega.py, etc.)
    matcher.py                  # Main matching engine
    confidence.py               # Confidence scoring logic
  interface/
    cli.py                      # Conversational Hinglish CLI
    prompts.py                  # Claude API system prompts for NLU + explanation
  tests/
    test_adversarial.py         # Adversarial edge-case test suite
    test_engine.py              # Unit tests for rule engine
```

## Critical Rules

1. **LLM never decides eligibility.** All matching is deterministic Python. Claude parses language and explains results. Period.
2. **Unknown != ineligible.** Missing data reduces confidence and triggers clarification. Never disqualify on missing info.
3. **Ambiguity is a feature, not a bug.** Flag it loudly. The system must say "I'm not sure because..." — this is what evaluators test.
4. **Preserve source text.** Every rule must link back to the exact government language it was parsed from.
5. **Log failures.** Every prompt that produced bad output, every edge case that broke the engine, every contradiction found. The failure log is a positive signal.
6. **Central schemes only.** State schemes are out of scope. Say "state schemes are Phase 2" in the architecture doc.
7. **Confidence scores must be traceable.** If someone asks "why 73%?", you must be able to point to exactly which fields contributed what.

## Autoresearch Integration

This workspace will be optimized by a separate Karpathy-style autoresearch workspace. To minimize rework:
- Keep scheme rules in JSON, not hardcoded
- Keep confidence weights configurable
- Keep the ambiguity map as a standalone data file the engine reads
- Document every assumption so the autoresearch pass can challenge them

## Python Environment

```bash
python3 -m venv venv && source venv/bin/activate
pip install anthropic httpx
```

No heavy dependencies needed. Pure Python rule engine. Claude API for NLU layer only.
