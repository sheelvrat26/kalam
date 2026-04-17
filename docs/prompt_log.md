# Prompt Log — Kalam Development

This log documents the iterative prompt chains used to build Kalam, including hypothesis → output → critique → revision cycles. Failures and rejections are documented as positive signals.

---

## Phase 0: Initial Research (Pre-Build)

### Prompt 1: Stochastic Consensus — Build Strategy
**Hypothesis:** 8 independent Claude agents analyzing the same problem statement will converge on architecture but diverge on implementation details, giving us signal on which decisions are robust.

**Command:** `/stochastic-consensus "Design an AI engine that matches Indian citizens to government welfare schemes they're eligible for. Must handle Hinglish, ambiguous eligibility, and adversarial testing."`

**Output:** 8 agents produced build plans. Key consensus points:
- 8/8: Rule engine, not ML (no training data exists)
- 8/8: LLM for language only, not eligibility decisions
- 7/8: JSON for scheme data (1 suggested SQLite)
- 6/8: Confidence scoring with ambiguity penalties
- 5/8: Ambiguity map as a first-class artifact

**Critique:** Agents over-indexed on web UI and under-indexed on the ambiguity map. None identified SECC 2011 staleness as the critical systemic issue — I had to discover that from the raw scheme data.

**Revision:** Elevated ambiguity map from "nice to have" to 20% of build time. Dropped web UI in favor of CLI.

---

### Prompt 2: Scheme Data Research
**Hypothesis:** MyScheme.gov.in summaries are sufficient for eligibility rules.

**Command:** `/research "Detailed eligibility rules for PM-KISAN, PMJAY, MGNREGA, PMAY, PM Ujjwala Yojana" depth=deep`

**Output:** Research revealed that MyScheme.gov.in descriptions are marketing summaries. Real eligibility lives in linked guideline PDFs and official portals.

**Failure:** Initial extraction missed critical exclusions:
- PM-KISAN: Missed professional license exclusion (doctors, lawyers)
- APY: Missed Oct 2022 tax-payer exclusion
- PMMVY: Found two conflicting benefit structures (1.0 vs 2.0)

**Revision:** Cross-referenced every scheme with 2-3 independent sources. Added source_text field to every rule for traceability. This became a core design principle.

---

### Prompt 3: Stochastic Consensus — 15 Scheme Research
**Hypothesis:** Research agents can extract structured eligibility rules from official sources with sufficient accuracy for the rule engine.

**Command:** `/stochastic-consensus "Extract detailed eligibility rules, documents required, ambiguities, and benefit details for these 15 central government schemes: [list]" N=5`

**Output:** `data/scheme_research_raw.md` — 487 lines of structured research.

**Failure found:** 
- Wikipedia PM-KISAN article still cited the pre-2019 2-hectare cap. Official portal doesn't mention it.
- IGNDPS disability threshold: 80% in central guidelines, 40% on multiple state portals.
- PMMVY premium: sources cited ₹330/year (2018 rate) vs ₹436/year (2022 rate).

**Revision:** Every ambiguity documented as-is, not resolved. The ambiguity map captures contradictions — the engine uses conservative (stricter) interpretation and flags the ambiguity.

---

## Phase 1: Data Foundation

### Prompt 4: schemes.json Structure
**Hypothesis:** A flat JSON structure with rules as `{field, operator, value, criticality}` tuples is sufficient for all 15 schemes.

**Attempt 1:** Built flat rule arrays.

**Failure:** PMJAY has OR logic (SECC OR age 70+). PMMVY has "any of 10 criteria" logic. Flat AND-chaining breaks these.

**Revision:** Moved complex logic into Python scheme classes. JSON stores reference data; Python handles evaluation. This was the right call — JSON-only would have required a DSL for OR/AND nesting, which is overkill at 15 schemes.

---

## Phase 2: Ambiguity Map

### Prompt 5: Cross-Scheme Analysis
**Hypothesis:** Most ambiguities are scheme-specific and can be documented per-scheme.

**Output:** Wrong. The biggest ambiguities are systemic:
- BPL definition (affects 5+ schemes)
- SECC 2011 staleness (affects PMJAY + PMUY)
- Family unit definition (varies across 7 schemes)
- Urban-rural boundary (affects 4 schemes)

**Revision:** Restructured ambiguity map with Section 2 (Systemic) before Section 3 (Scheme-specific). Added cross-scheme conflict matrix (Section 5). Added document dependency graph (Section 4) — this was an unexpected finding that emerged from mapping prerequisite chains.

### Prompt 6: Document Dependency Discovery
**Hypothesis:** Documents are simple checklists per scheme.

**Failure:** Discovered circular dependency: Aadhaar → ration card → Aadhaar (for different purposes). A citizen without ANY identity document faces a bootstrapping problem that no single scheme addresses.

**Revision:** Added dependency loop diagram to ambiguity map. Engine now recommends PMJDY as entry point (most lenient ID requirements).

---

## Phase 3: Matching Engine

### Prompt 7: Confidence Scoring Design
**Hypothesis:** Simple `(passed / total) * 100` is sufficient for confidence.

**Attempt 1:** Implemented base formula.

**Failure:** A profile with 3/4 rules passed but the missing field was "BPL status" scored 75% — same as one missing "has Aadhaar." But BPL is far more impactful for NSAP schemes than Aadhaar is.

**Revision:** Added weighted penalties:
- Critical missing fields: -15
- Non-critical missing: -5
- Ambiguity penalties: -5 to -20 based on ambiguity map weights
- Hard disqualifiers: instant 0

### Prompt 8: PMJAY OR Logic Bug
**Hypothesis:** Individual rule evaluations with is_hard_disqualifier=False will handle OR conditions.

**Attempt 1:** PMJAY emitted two rules (SECC check, age check) both marked non-hard. For a 72-year-old non-SECC citizen: SECC=FAIL, age=PASS.

**Failure:** Confidence scorer treated the SECC FAIL as a regular failure → INELIGIBLE, even though the age path passed.

**Root cause:** The scorer doesn't understand OR semantics — any FAIL triggers disqualification.

**Revision:** Restructured PMJAY to emit a single combined rule: "SECC OR age 70+". The scheme class evaluates the OR internally and emits PASS/FAIL/UNKNOWN for the combined condition. This is the correct pattern for OR-gated schemes.

**Test added:** `test_pmjay_or_logic()` — verifies both paths work independently.

---

## Phase 4: Conversational Interface

### Prompt 9: Hinglish NLU System Prompt
**Hypothesis:** A detailed system prompt with field mapping examples will enable reliable Hinglish → Profile extraction.

**Attempt 1:** Simple prompt: "Extract profile fields from the user's input."

**Failure:** Claude interpreted "main kisan hoon" as occupation="kisan" instead of occupation="farmer" (the engine's canonical value). "BPL card hai" was extracted as bpl_status=True without asking for card type (AAY vs PHH — critical for some schemes).

**Revision:** Added explicit mapping table in system prompt:
- Hinglish patterns → canonical field values
- Land unit conversions (bigha → acres)
- Instructions to ask for card type, not just boolean
- READY signal to trigger engine evaluation

### Prompt 10: Explanation Prompt Design
**Hypothesis:** Claude can explain eligibility results in user-appropriate language without a specialized prompt.

**Attempt 1:** Generic prompt: "Explain these results."

**Failure:** Claude produced bureaucratic language ("You are deemed eligible under the provisions of..."). Unusable for first-time digital users.

**Revision:** Dedicated EXPLANATION_PROMPT with rules:
- Use same language as user (Hinglish if they spoke Hinglish)
- Actionable instructions ("Aapko ye karna hai...")
- Amounts in ₹ notation
- Document prerequisites with where to get them
- Encouraging tone for intimidated users

---

## Phase 5: Adversarial Testing

### Prompt 11: Edge Case Design
**Hypothesis:** Standard profiles will reveal engine weaknesses.

**Attempt 1:** Tested with "normal" profiles (farmer, urban worker, widow).

**Failure:** All passed easily. No interesting failures found — the engine handles straightforward cases well.

**Revision:** Designed 10 profiles targeting specific failure modes:
- Status contradictions (remarried widow, GST+BPL)
- Boundary conditions (income ±500, age 17/41)
- Infrastructure gaps (no bank account, no disability certificate)
- Geographic ambiguity (peri-urban, migrant)
- Document-reality gaps (disabled without certificate)

**Key finding from Test 5:** Peri-urban residents are genuinely excluded from both rural AND urban schemes. This is a real policy gap, not an engine bug. Documented as a feature of the system (correct behavior = flagging the gap).

**Key finding from Test 10:** GST-registered trader claiming BPL is a contradictory signal, but the engine handles it gracefully — each scheme evaluates independently. No false confidence.

---

## Rejected Approaches (Summary)

| What | Why Rejected |
|---|---|
| ML classifier for eligibility | No training data, unexplainable, fails audit |
| Claude-as-matcher | Hallucination risk on safety-critical decisions |
| SQLite/PostgreSQL for rules | Overkill at 15 schemes, adds deployment dependency |
| Custom DSL for eligibility rules | Requires building and maintaining a parser; Python classes are simpler |
| Web UI | Beyond scope; CLI sufficient for evaluation. Presentation wins ≠ UI polish. |
| React/Streamlit frontend | Same as above — evaluators test the engine, not the interface |
| Scraping MyScheme.gov.in API | API changes frequently, no stable endpoint. Manual extraction more reliable. |
| Single confidence formula for all schemes | OR-gated schemes (PMJAY, PMMVY) need custom evaluation logic |

---

*This log is maintained alongside development. Each entry captures the hypothesis that motivated the prompt, the output, what failed, and what was revised. Zero-failure logs are red flags — real engineering involves discovery and correction.*
