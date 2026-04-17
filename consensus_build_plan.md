# Consensus Build Plan: Kalam
*Generated: 2026-04-08 | Method: Stochastic consensus, 8 independent agents*

## Executive Summary

Eight independent agents converged overwhelmingly on three points: MyScheme.gov.in is the canonical data source, a rule-based engine decisively beats ML for this problem, and the ambiguity map is the single highest-leverage artifact for scoring well. The consensus architecture is clear — Python rule engine for matching logic, Claude as a language I/O layer only (never in the decision path), and a confidence scoring system derived from field-level ambiguity. The strongest strategic insight, reached by 7/8 agents, is that the ambiguity map *is* the submission — it demonstrates depth of work, AI fluency, and clarity of thought simultaneously, which maps directly to 80% of the rubric.

## Consensus Findings (>60% agent agreement)

These claims were independently reached by most agents — highest confidence.

- **MyScheme.gov.in is the primary/canonical data source** — 8/8 agents. Universal agreement. No agent suggested an alternative primary source.
- **Rule-based engine beats ML/classifiers** — 8/8 agents. Reasons cited: no labeled training data, explainability is scored, eligibility criteria are discrete/categorical, auditable decisions required for adversarial testing.
- **The ambiguity map is the highest-leverage artifact** — 7/8 agents (all except Agent 3, who still builds one but ranks confidence scoring higher). Phrased as "the ambiguity map IS the submission" by Agents 1, 2, 4; "spend disproportionate time on ambiguity map" by Agents 5, 6, 8; "highest-leverage artifact" by Agent 7.
- **Haqdarshak is the primary existing competitor/prior art** — 7/8 agents. Differentiator must be explainability + transparency layer, not just matching.
- **Keep Claude/LLM out of the decision path** — 7/8 agents. Use LLM for language I/O (Hinglish parsing, explanation generation) only. Agent 6 most emphatic: "LLM hallucinating eligibility" is the critical risk.
- **"Family unit" definition is a top ambiguity** — 6/8 agents flagged this. Varies scheme-by-scheme (household vs individual, joint vs nuclear family).
- **Zero failures in prompt log = red flag** — 5/8 agents. Judges will see fabrication. Deliberately test to breaking and document failures honestly.
- **Karpathy's iterative generate-critique-regenerate loop = prompt log structure** — 7/8 agents. The prompt log should read as a dialogue of hypothesis → attack → revision.
- **Income threshold ambiguity (annual vs monthly, household vs individual)** — 6/8 agents flagged as a core data challenge.
- **Confidence scoring must be formula-based, not arbitrary** — 6/8 agents. Derived from field-level completeness and ambiguity classifications.
- **Scope to central schemes only; state schemes are a trap** — 5/8 agents explicitly stated this. Hard cap recommended at 15-20 central schemes.

## Contested Points (agents split)

Genuine disagreements that reveal real uncertainty.

- **MyScheme.gov.in scheme count: 300-700 vs 3,000+** — 5 agents say 700+, 2 agents say 3,000+, 1 agent says 300+. The 3,000+ figure likely includes state schemes; 700+ is central schemes. The 300+ figure may count only those with structured eligibility fields. *Resolution: cite "700+ schemes (central)" and note 3,000+ including state-level.*

- **Hinglish NLP difficulty** — 4 agents say it's largely solved by Claude zero-shot / easy / not a differentiator (Agents 1, 2, 4, 7). 3 agents say it's genuinely hard due to mid-sentence code-switching and slot ambiguity (Agents 3, 5, 6). Agent 6 makes the strongest case: the hard part isn't linguistic parsing but *slot ambiguity* — "Main kisan hoon" tells you occupation but not land size. *Resolution: don't over-invest in NLU, but do invest in clarifying questions when slots are ambiguous.*

- **Phase ordering: Ambiguity Map before or after Rule Engine?** — 4 agents build ambiguity map first (Agents 1, 2, 5, 6), 3 build rule engine first then map ambiguities (Agents 3, 4, 7), 1 builds them on same day (Agent 8). Agent 3 is most explicit: "build ambiguity map BEFORE the engine to avoid encoding wrong assumptions." *Resolution: build ambiguity map first — it informs the engine design, and the cost of doing it after is encoding bad assumptions.*

- **Interface time allocation** — ranges from 10% (Agents 3, 5) to 20% (Agents 6, 7). Disagreement reflects whether judges care about polish vs depth. *Resolution: 15% — functional conversational interface, not polished UI.*

- **MyScheme API vs HTML scraping** — Agent 3 says undocumented API exists (frontend intercept gives JSON). Agent 6 says API is beta but HTML scraping is more reliable. Most agents don't specify method. *Resolution: try API first, fall back to HTML scraping.*

## Outlier Insights (single-agent, worth flagging)

Claims only one agent made. For each: hallucination or hidden gem?

- **Document dependency loops (need Aadhaar → ration card → income proof → PM-KISAN)** — Agent 6. **Hidden gem.** This is a real and well-documented problem in Indian welfare delivery. Mapping these loops would be a standout differentiator in adversarial testing and shows genuine domain understanding.

- **~40% MGNREGA entitlements unclaimed, ~20M PM-KISAN ghost/ineligible beneficiaries** — Agent 8. **Likely real.** These are commonly cited figures in Indian welfare literature (CAG reports, NIPFP studies). Useful for framing the problem's scale in the presentation.

- **NIPFP estimates ₹1.5-2L Cr/year in unclaimed benefits** — Agent 6. **Likely real.** NIPFP is a credible source. Verify the exact figure before citing, but the order of magnitude is consistent with other estimates.

- **OpenCity.in is largely defunct — don't cite as competitor** — Agent 5. **Likely real.** Worth verifying, but the caution is sound — citing dead competitors looks under-researched.

- **Temporal eligibility as adversarial case** — Agent 8. **Hidden gem.** Schemes have enrollment windows, age cutoffs at application time, seasonal eligibility. This is a category of edge case most agents missed and would be impressive in adversarial testing.

- **Geographic ambiguity as adversarial case** — Agent 8. **Hidden gem.** Domicile vs residence vs work location — different schemes use different definitions.

- **Each scheme as standalone Python class with check_eligibility → MatchResult** — Agent 5. **Practical gem.** Clean, testable, extensible architecture pattern. Easy to demonstrate in live testing.

- **Multi-agent comparison for handling ambiguity** — Agent 7 (citing Karpathy). **Interesting but over-engineered** for the scope of this task. The generate-critique loop is sufficient.

- **MyScheme descriptions are marketing summaries — real eligibility in linked PDFs** — Agent 6. **Critical practical insight.** This means the scraping pipeline must go one level deeper than most agents assumed. Affects time allocation for data phase.

## Consensus Build Plan

Phase-by-phase, synthesized from all 8 agents. Total time assumes ~16-20 working hours.

### Phase 1: Data Foundation (15-20% | ~3h)
**What:** Scrape/extract eligibility criteria from MyScheme.gov.in for 15 central schemes.
- Start with 5 flagship schemes (PM-KISAN, PM-AWAS, MGNREGA, Ayushman Bharat, PM-SVANidhi) — these cover the most adversarial surface area.
- Try MyScheme API (frontend network intercept) first; fall back to HTML scraping.
- **Critical:** Don't stop at summary pages. Agent 6 warns real eligibility lives in linked PDFs/guidelines.
- Extract: eligibility fields, thresholds, required documents, enrollment windows.
- Log every data ambiguity encountered — these feed Phase 2.

### Phase 2: Ambiguity Map (20% | ~3-4h)
**What:** Classify every eligibility field across all 15 schemes by ambiguity level.
- Categories: `clear` (binary, no interpretation needed), `ambiguous` (multiple valid readings), `missing` (not specified in source).
- Key ambiguities to map (consensus): family unit definition, income thresholds (annual/monthly, household/individual), age at application vs enrollment, land ownership vs cultivation, domicile vs residence.
- Document dependency loops (Agent 6): which documents require other documents.
- This artifact is the backbone of the submission. It demonstrates depth, domain understanding, and AI fluency simultaneously.

### Phase 3: Matching Engine + Confidence Scoring (25% | ~4-5h)
**What:** Python rule engine that matches user profiles to schemes with explainable confidence scores.
- Architecture: each scheme = Python class with `check_eligibility(profile) → MatchResult`.
- `MatchResult` contains: `eligible` (bool/enum), `confidence` (0-100), `explanation` (human-readable), `missing_fields` (list), `ambiguous_fields` (list with clarifying questions).
- Confidence formula (consensus): start at 100, subtract per missing/ambiguous field weighted by criticality. Hard disqualifiers (wrong gender, wrong state) = 0 immediately. Partial matches return 40-80 with explanation of what's uncertain.
- Keep all logic deterministic. No LLM in the decision path.

### Phase 4: Conversational Interface (15% | ~2-3h)
**What:** Claude-powered Hinglish interface for user input and result explanation.
- Claude handles: parsing user input (Hinglish → structured profile), generating explanations of results, asking clarifying questions for ambiguous slots.
- Few-shot examples for common Hinglish patterns.
- Key: when user input is ambiguous (Agent 6's "Main kisan hoon" example), generate clarifying questions rather than guessing.
- Output: ranked list of schemes with confidence, explanation per scheme, and "what you'd need to confirm" section.

### Phase 5: Adversarial Testing (15% | ~2-3h)
**What:** Deliberately break the system and document how it breaks.
- Test categories (consensus): boundary income cases, family unit edge cases, temporal eligibility windows, geographic ambiguity, document-reality gaps, contradictory user inputs.
- For each failure: document the input, expected behavior, actual behavior, root cause, fix applied (or why unfixable).
- **Do not fix all failures.** Some should remain as documented known limitations — this is more credible than a "perfect" system.

### Phase 6: Prompt Log + Architecture Doc (10% | ~1-2h)
**What:** Structure the prompt log as a Karpathy-style hypothesis → attack → revision narrative.
- Every major design decision should show: initial approach → what went wrong → revised approach.
- Include at least 3-4 genuine failures and pivots.
- Architecture doc: system diagram, data flow, confidence scoring formula, ambiguity classification schema.
- Prompt log must be real and started from the first prompt of the project.

## Consensus Architecture

```
┌─────────────────────────────────────────────┐
│           User (Hinglish / English)         │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│  Claude Language Layer (I/O only)           │
│  - Parse user input → structured profile    │
│  - Generate clarifying questions            │
│  - Explain results in user's language       │
│  - NOT in decision path                     │
└──────────────────┬──────────────────────────┘
                   │ structured profile dict
┌──────────────────▼──────────────────────────┐
│  Python Rule Engine (deterministic)         │
│  - SchemeClass.check_eligibility(profile)   │
│  - Returns MatchResult per scheme           │
│  - Confidence = f(field completeness,       │
│    ambiguity weights from ambiguity map)    │
└──────────────────┬──────────────────────────┘
                   │ list[MatchResult]
┌──────────────────▼──────────────────────────┐
│  Ambiguity Map (static reference)           │
│  - Field-level classification per scheme    │
│  - Drives confidence weights                │
│  - Drives clarifying question generation    │
└─────────────────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│  Scheme Data Store                          │
│  - 15 central schemes from MyScheme.gov.in  │
│  - Structured eligibility criteria          │
│  - Document requirements                    │
└─────────────────────────────────────────────┘
```

**Key design principle (8/8 consensus):** The LLM is a translator, not a decision-maker. All eligibility logic is deterministic Python. This makes the system auditable, testable, and robust under adversarial probing.

## Key Data & Numbers

| Claim | Value | Agents citing | Confidence |
|---|---|---|---|
| MyScheme.gov.in scheme count (central) | ~700 | 5/8 | High (others count differently) |
| MyScheme.gov.in total (central + state) | 3,000+ | 2/8 | Medium |
| Unclaimed benefits (India, annual) | ₹1.5-2L Cr | 1/8 (Agent 6) | Medium — verify NIPFP source |
| MGNREGA unclaimed entitlements | ~40% | 1/8 (Agent 8) | Medium — consistent with CAG data |
| PM-KISAN ghost beneficiaries | ~20M | 1/8 (Agent 8) | Medium — verify |
| Recommended scheme scope | 15 central | 5/8 | High |
| Flagship schemes to start with | PM-KISAN, PM-AWAS, MGNREGA, Ayushman Bharat, PM-SVANidhi | 4/8 | High |

## Top Strategic Insights (ranked by consensus)

1. **"The ambiguity map IS the submission"** — 7/8 agents. It hits Depth of Work (maps real-world complexity), AI Fluency (shows how you used AI to identify ambiguities), and Clarity of Thought (structured classification). This single artifact covers 80% of the rubric.

2. **Keep LLM out of the decision path** — 7/8 agents. Deterministic rule engine for matching; Claude for language I/O only. Judges can trace every decision. Adversarial testing can't break it by tricking the LLM.

3. **Prompt log as hypothesis-attack-revision narrative** — 7/8 agents. Structure it like Karpathy's autoresearch. Show thinking, not just doing. Zero failures = fabrication signal.

4. **Confidence scoring must be formula-derived, not vibes** — 6/8 agents. Derive weights from ambiguity map. Field-level, not scheme-level. Hard disqualifiers = instant zero.

5. **Scope hard to central schemes only** — 5/8 agents. State schemes are a trap — exponential complexity, inconsistent data, no time to do well. 15 central schemes done deeply beats 100 done shallowly.

6. **Document dependency loops are a differentiator** — 1/8 agents (Agent 6), but extremely high value. Mapping "you need X to get Y to prove Z" shows genuine domain knowledge that most submissions will lack.

## Biggest Risks (ranked by consensus)

1. **LLM hallucinating eligibility criteria** — 7/8 agents. Mitigation: LLM never touches decision logic. All rules are hand-coded or rule-extracted.

2. **Income threshold ambiguity** — 6/8 agents. Annual vs monthly, household vs individual, pre-tax vs post-tax. Mitigation: flag as ambiguous, ask clarifying questions, show confidence impact.

3. **Scope creep into state schemes** — 5/8 agents. Mitigation: hard cap at 15 central schemes. Say "state schemes are Phase 2" in the presentation.

4. **MyScheme data quality / inconsistent formatting** — 4/8 agents. Field names inconsistent, real eligibility in linked PDFs not summary pages. Mitigation: manual verification of extracted rules for all 15 schemes.

5. **Prompt log fabrication appearance** — 5/8 agents. Mitigation: start logging from first prompt, include genuine failures, show pivots.

6. **Confident wrong answers** — 3/8 agents (Agents 2, 3, 6). Worse than "I don't know." Mitigation: confidence scoring with clear "insufficient data" responses for low-confidence matches.

## Open Questions (recurring)

- **How to handle schemes with enrollment windows that have closed?** Show as "eligible but window closed" or exclude? (Agents 5, 8)
- **What constitutes a "document" for document dependency mapping?** Aadhaar, ration card, caste certificate — but what about bank passbook, land records? (Agent 6)
- **How deep to go on each scheme?** 15 schemes with full ambiguity mapping, or 30 schemes with surface-level rules? (Agents 2, 4, 7) — consensus leans toward fewer + deeper.
- **Should the system suggest "next best action" (e.g., "get a caste certificate first, then apply for X")?** (Agent 6) — high value but time-intensive.
- **Hinglish: how many few-shot examples are enough for Claude to reliably extract structured data?** (Agents 1, 3, 5) — needs empirical testing during Phase 4.

## Sources

| Source | Type | Agents citing |
|---|---|---|
| MyScheme.gov.in | Primary data source | 8/8 |
| Haqdarshak | Competitor / prior art | 7/8 |
| Jan Samarth / Jan Saathi | Competitor | 3/8 |
| OpenCity.in | Competitor (possibly defunct) | 2/8 |
| NIPFP (unclaimed benefits study) | Impact framing | 1/8 |
| CAG reports (MGNREGA, PM-KISAN audits) | Impact framing | 1/8 |
| Karpathy (autoresearch / vibe coding) | Methodology reference | 7/8 |
