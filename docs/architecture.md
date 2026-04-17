# Architecture Document — Kalam Scheme Matching Engine

## System Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                        USER INPUT                            │
│         (Hinglish / Hindi / English, free-form text)         │
└──────────────────────┬───────────────────────────────────────┘
                       │
                       ▼
┌──────────────────────────────────────────────────────────────┐
│                  CLAUDE LANGUAGE LAYER                        │
│                  interface/cli.py + prompts.py                │
│                                                              │
│  ┌─────────────┐   ┌──────────────┐   ┌─────────────────┐  │
│  │  NLU Parse   │   │  Slot Fill   │   │  Explain Results │  │
│  │  Hinglish →  │   │  Ask missing │   │  Results →       │  │
│  │  Profile JSON │   │  fields      │   │  plain language  │  │
│  └──────┬──────┘   └──────┬───────┘   └────────▲────────┘  │
│         │                  │                     │           │
│         │   Claude API     │   Claude API        │           │
│         │   (I/O ONLY —    │   (clarifying       │           │
│         │    never in       │    questions)       │           │
│         │    decision path) │                     │           │
└─────────┼──────────────────┼─────────────────────┼──────────┘
          │                  │                     │
          ▼                  │                     │
┌─────────────────────────────────────────────────────────────┐
│                 PYTHON RULE ENGINE                            │
│                 engine/matcher.py                             │
│                                                              │
│  ┌──────────────┐                                           │
│  │ Profile       │  Dataclass with 40+ fields               │
│  │ (models.py)   │  Populated from Claude NLU output        │
│  └──────┬───────┘                                           │
│         │                                                    │
│         ▼                                                    │
│  ┌──────────────────────────────────────────────────┐       │
│  │  18 Scheme Classes  (engine/schemes/*.py)         │       │
│  │                                                    │       │
│  │  Each implements:                                  │       │
│  │    check_eligibility(profile) → MatchResult        │       │
│  │                                                    │       │
│  │  Per rule: PASS / FAIL / UNKNOWN                   │       │
│  │  Hard disqualifiers → instant rejection            │       │
│  │  Ambiguity flags → from ambiguity map              │       │
│  └──────────────┬───────────────────────────────────┘       │
│                 │                                            │
│                 ▼                                            │
│  ┌──────────────────────────────────────────────────┐       │
│  │  Confidence Scorer  (engine/confidence.py)        │       │
│  │                                                    │       │
│  │  confidence = (passed/total) × 100                 │       │
│  │              - ambiguity_penalties                  │       │
│  │              - missing_field_penalties              │       │
│  │                                                    │       │
│  │  Thresholds:                                       │       │
│  │    ≥80% → ELIGIBLE                                 │       │
│  │    60-79% → LIKELY_ELIGIBLE                        │       │
│  │    <60% → INSUFFICIENT_DATA                        │       │
│  │    Hard fail → INELIGIBLE (0%)                     │       │
│  └──────────────┬───────────────────────────────────┘       │
│                 │                                            │
│                 ▼                                            │
│  ┌──────────────────────────────────────────────────┐       │
│  │  Ranked Results                                    │       │
│  │  Sorted: Eligible → Likely → Insufficient → No     │       │
│  │  Each with: confidence, rule trace, ambiguities    │       │
│  └──────────────────────────────────────────────────┘       │
└──────────────────────────────────────────────────────────────┘
          │
          ▼
┌──────────────────────────────────────────────────────────────┐
│                  STATIC DATA LAYER                            │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ schemes.json  │  │ ambiguity_   │  │ scheme_      │      │
│  │ 18 schemes    │  │ map.md       │  │ research_    │      │
│  │ structured    │  │ penalties    │  │ raw.md       │      │
│  │ rules         │  │ & weights    │  │ source data  │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────────────────────────────────────────────┘
```

---

## 3 Key Technical Decisions

### Decision 1: Deterministic Rule Engine vs. ML Classifier

| | Rule Engine (chosen) | ML Classifier (rejected) |
|---|---|---|
| **Explainability** | Every output traceable to a specific rule and source text | Black-box confidence scores |
| **Auditability** | Government schemes require auditable decisions | Cannot explain "why 73%" |
| **Training data** | No labeled dataset of citizen → scheme matches exists | Would need thousands of labeled examples |
| **Adversarial robustness** | Deterministic — same input always produces same output | Adversarial inputs can flip predictions |
| **Maintenance** | Update one rule when a scheme changes | Retrain entire model |

**Why rejected:** No labeled training data exists. Eligibility decisions must be explainable and auditable — a citizen should be able to see exactly why they were marked eligible or not, traced to specific government language. ML classifiers cannot provide this. Additionally, evaluators will adversarially test the system — ML models degrade gracefully (wrong with low confidence) rather than failing explicitly, which masks errors.

### Decision 2: Claude as NLU-Only vs. Claude as Eligibility Matcher

| | NLU-Only (chosen) | Claude-as-Matcher (rejected) |
|---|---|---|
| **Hallucination risk** | Zero — Claude never makes eligibility decisions | High — LLMs hallucinate scheme details |
| **Testability** | Rule engine has deterministic unit tests | LLM outputs are non-deterministic |
| **Adversarial robustness** | Rule engine immune to prompt injection on eligibility | Adversarial prompts could manipulate decisions |
| **Claude's role** | Parse Hinglish → Profile dict, explain results | Would need to know all 15 schemes, 200+ rules |
| **Update cost** | Change Python rules | Re-engineer prompts for every scheme change |

**Why rejected:** Eligibility matching is safety-critical — incorrect results could cause a citizen to miss benefits they deserve. LLMs hallucinate, and hallucinated eligibility is worse than "I don't know." The NLU-only approach means Claude handles what it's good at (language understanding) while deterministic code handles what requires precision (rule evaluation).

### Decision 3: JSON Flat Rules vs. DSL/Database

| | JSON + Python Classes (chosen) | Custom DSL (rejected) | Database (rejected) |
|---|---|---|---|
| **Complexity** | 15 schemes, ~150 rules | Overkill | Overkill |
| **Auditability** | JSON readable by non-engineers, Python classes are explicit | DSL requires learning a new language | SQL queries are opaque |
| **Portability** | Single-file, version-controlled | Requires interpreter | Requires DB server |
| **Scheme-specific logic** | Python classes handle OR conditions, dependency chains | DSL would need to model all edge cases | Relational model awkward for OR/AND nesting |
| **Future-proofing** | Add a .py file for new scheme | Extend DSL grammar | New migration |

**Why rejected:** At 15 schemes, a database or DSL adds infrastructure complexity without proportional benefit. JSON is human-readable (a government officer can verify the rules), Python classes allow complex logic (PMJAY's OR condition, PMMVY's category criteria), and the whole system is a single `git clone` with no external dependencies. If Kalam scales to 700+ schemes (full MyScheme.gov.in catalog), a database becomes justified — but that's Phase 3.

---

## 2 Critical Production-Readiness Gaps

### Gap 1: State-Level Scheme Variations Not Modeled

**What's missing:** The engine models central government rules only. In practice:
- BPL definitions vary by state (no national standard)
- NSAP pension amounts depend on state top-ups (₹0 to ₹1,800/month)
- IGNDPS disability threshold is 80% centrally but 40% in many states
- PMAY urban-rural boundaries are state-administered
- Several states have parallel schemes (Rythu Bandhu, Aarogyasri, KALIA)

**Impact:** A citizen in Kerala gets very different effective benefits than one in Bihar for the same central scheme. The engine currently flags this as ambiguity but cannot quantify the difference.

**Path to resolution:** State module system — `engine/states/kerala.py`, `engine/states/bihar.py` etc. — that override central defaults. Requires state-by-state data collection (28 states × 15 schemes = 420 rule variants).

### Gap 2: No Real-Time Scheme Update Mechanism

**What's missing:** Eligibility rules are point-in-time snapshots encoded in `data/schemes.json` and `engine/schemes/*.py`. Government schemes change:
- APY excluded tax payers in Oct 2022
- PMJAY added 70+ expansion in 2024
- PMMVY was restructured from 1.0 to 2.0
- PMUY expanded priority categories in 2.0
- Interest rates and benefit amounts change quarterly/annually

**Impact:** The engine could show outdated eligibility information if rules change after deployment. There is no mechanism to detect or pull updates.

**Path to resolution:** A monitoring agent that periodically scrapes MyScheme.gov.in and official portals, diffs against current rules, and flags changes for human review before updating. Full automation is risky (misinterpreting a notification as a rule change); human-in-the-loop review is safer.

---

## File Structure

```
kalam/
├── CLAUDE.md                          # Project specification
├── consensus_build_plan.md            # Initial 8-agent consensus analysis
├── data/
│   ├── schemes.json                   # Structured eligibility rules (18 schemes)
│   └── scheme_research_raw.md         # Pre-researched raw data
├── docs/
│   ├── ambiguity_map.md               # Field classifications, penalties, dependency loops
│   ├── architecture.md                # This document
│   ├── adversarial_results.md         # 10 edge-case profiles with results
│   └── prompt_log.md                  # Full prompt log with rejections
├── engine/
│   ├── __init__.py
│   ├── models.py                      # Profile, MatchResult, RuleEvaluation dataclasses
│   ├── matcher.py                     # Main matching engine + formatting
│   ├── confidence.py                  # Confidence scoring + explanation generation
│   └── schemes/
│       ├── __init__.py                # ALL_SCHEMES registry
│       ├── base.py                    # BaseScheme with eval_* helpers
│       ├── pm_kisan.py                # PM Kisan Samman Nidhi
│       ├── mgnrega.py                 # MGNREGA
│       ├── pmjay.py                   # Ayushman Bharat (PMJAY) — OR logic
│       ├── pmay_urban.py              # PMAY Urban
│       ├── pmuy.py                    # PM Ujjwala Yojana
│       ├── pmjdy.py                   # PM Jan Dhan Yojana
│       ├── apy.py                     # Atal Pension Yojana
│       ├── pmsby.py                   # PM Suraksha Bima Yojana
│       ├── pmjjby.py                  # PM Jeevan Jyoti Bima Yojana
│       ├── ssy.py                     # Sukanya Samriddhi Yojana
│       ├── pmmvy.py                   # PM Matru Vandana Yojana — complex OR criteria
│       ├── nsap.py                    # NSAP (IGNOAPS, IGNWPS, IGNDPS, NFBS)
│       ├── pm_vishwakarma.py          # PM Vishwakarma
│       ├── pm_svanidhi.py             # PM SVANidhi
│       └── samagra_shiksha.py         # Samagra Shiksha Abhiyan
├── interface/
│   ├── __init__.py
│   ├── cli.py                         # Conversational CLI with Hinglish support
│   └── prompts.py                     # Claude API system prompts
├── tests/
│   ├── __init__.py
│   ├── test_engine.py                 # 6 unit tests for rule engine
│   └── test_adversarial.py            # 10 adversarial edge-case tests
└── venv/                              # Python 3.13 virtual environment
```

---

## Technology Stack

| Component | Technology | Justification |
|---|---|---|
| Rule engine | Pure Python 3.13 | No external dependencies, deterministic, auditable |
| NLU layer | Claude API (claude-opus-4-6) | Best Hinglish understanding, structured extraction |
| Data store | JSON files | Human-readable, version-controlled, no DB overhead |
| Interface | CLI (stdin/stdout) | Sufficient for evaluation; web UI is Phase 2 |
| Testing | Python scripts (no framework) | Zero dependencies, evaluators can run with `python3` |
