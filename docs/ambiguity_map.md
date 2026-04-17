# Ambiguity Map — Kalam Scheme Matching Engine

This document classifies every eligibility field across 15 central government schemes as **clear**, **ambiguous**, or **missing**. It is the primary input to the confidence scoring system and drives clarifying question generation.

**Methodology:** Each scheme's eligibility criteria were extracted from MyScheme.gov.in, official ministry portals, and linked guideline PDFs. Fields were classified by cross-referencing multiple sources. A field is "ambiguous" if official sources contradict each other, use undefined terms, or leave implementation to state discretion.

---

## 1. Field-Level Classification Matrix

### Legend
- ✅ **Clear** — Unambiguous, machine-evaluable rule
- ⚠️ **Ambiguous** — Contradictory sources, undefined terms, or state-dependent interpretation
- ❌ **Missing** — Rule exists but no official definition/threshold available
- ➖ **N/A** — Field not relevant to this scheme

| Field | PM-KISAN | MGNREGA | PMJAY | PMAY-U | PMUY | PMJDY | APY | PMSBY | PMJJBY | SSY | PMMVY | IGNOAPS | IGNWPS | IGNDPS | NFBS | Vishwa. | SVANidhi | Samagra |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Age | ➖ | ✅ 18+ | ⚠️ 70+ OR | ➖ | ✅ 18+ | ✅ 10+ | ✅ 18-40 | ✅ 18-70 | ✅ 18-50 | ✅ ≤10 | ✅ 18+ | ✅ 60+ | ✅ 40-59 | ✅ 18-59 | ✅ 18-59 | ✅ 18+ | ➖ | ➖ |
| Gender | ➖ | ➖ | ➖ | ➖ | ✅ F | ➖ | ➖ | ➖ | ➖ | ✅ F | ✅ F | ➖ | ✅ F | ➖ | ➖ | ➖ | ➖ | ➖ |
| Income | ✅ no-tax | ➖ | ➖ | ⚠️ self-decl | ➖ | ➖ | ✅ no-tax | ➖ | ➖ | ➖ | ⚠️ <8L | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ |
| BPL status | ➖ | ➖ | ➖ | ➖ | ⚠️ varies | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ⚠️ varies | ⚠️ varies | ⚠️ varies | ⚠️ varies | ➖ | ➖ | ➖ |
| SECC 2011 | ➖ | ➖ | ⚠️ stale | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ |
| Urban/Rural | ➖ | ✅ rural | ➖ | ✅ urban | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ✅ urban | ➖ |
| Occupation | ✅ farmer | ➖ | ⚠️ SECC occ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ⚠️ 18 trades | ✅ vendor | ➖ |
| Land ownership | ⚠️ cap? | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ |
| Bank account | ✅ req | ➖ | ➖ | ✅ req | ✅ req | ➖ | ✅ req | ✅ req | ✅ req | ➖ | ✅ req | ➖ | ➖ | ➖ | ➖ | ✅ req | ✅ req | ➖ |
| Aadhaar | ✅ req | ✅ for DBT | ✅ req | ✅ req | ✅ req | ➖ | ✅ req | ✅ req | ✅ req | ➖ | ✅ req | ✅ req | ✅ req | ✅ req | ✅ req | ✅ req | ✅ req | ➖ |
| Family defn | ➖ | ⚠️ household | ⚠️ family | ⚠️ nuclear | ⚠️ household | ➖ | ➖ | ➖ | ➖ | ✅ 2 girls | ⚠️ family | ➖ | ➖ | ➖ | ➖ | ⚠️ family | ➖ | ➖ |
| Disability | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ⚠️ partial | ➖ | ➖ | ✅ 40%+ | ➖ | ➖ | ⚠️ 80/40? | ➖ | ➖ | ➖ | ⚠️ CWSN |
| Caste/category | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ➖ | ✅ SC/ST etc | ➖ | ➖ | ➖ | ➖ | ⚠️ vs occ | ➖ | ➖ |

---

## 2. Systemic Ambiguities (Cross-Scheme)

These ambiguities affect multiple schemes and represent structural gaps in India's welfare architecture.

### 2.1 "BPL" Has No National Standard

| Aspect | Problem |
|---|---|
| **Affected schemes** | PMUY, IGNOAPS, IGNWPS, IGNDPS, NFBS |
| **Root cause** | No uniform national BPL income threshold. SECC 2011 differs from state BPL lists. A family can appear on one list but not another. |
| **Consequence for engine** | Cannot deterministically evaluate `bpl_status = true`. Must ask user for ration card type AND state, then apply best-effort mapping. |
| **Confidence impact** | -20% penalty when BPL is self-reported without ration card type. -10% when ration card type known but state mapping unavailable. |

### 2.2 SECC 2011 Data Staleness

| Aspect | Problem |
|---|---|
| **Affected schemes** | PMJAY (primary), PMUY (partial) |
| **Root cause** | SECC 2011 survey is 15+ years old. No re-survey conducted. Families that escaped poverty remain listed; newly impoverished families are excluded. |
| **Consequence for engine** | User may meet deprivation criteria in reality but not be in SECC database. Engine must flag: "You may qualify based on your profile, but actual eligibility depends on SECC listing. Check at beneficiary.nha.gov.in." |
| **Confidence impact** | -15% when user reports deprivation criteria match but SECC enrollment status is unknown. |

### 2.3 "Family Unit" Varies Per Scheme

| Scheme | Family Definition | Source |
|---|---|---|
| PM-KISAN | "Farmer family" — husband, wife, minor children | Official FAQ |
| PMAY-Urban | Husband, wife, unmarried children. Married adult children = separate family. | Guidelines |
| MGNREGA | "Household" — all members sharing a common kitchen. Could include extended family. | Act text |
| PMUY | "Household" — linked to ration card unit. | Portal FAQ |
| PMMVY | "Family" — undefined. Income counted for "family" but family boundary not stated. | Guidelines |
| PM Vishwakarma | Husband, wife, minor children. Adult sons unclear. | Portal FAQ |
| SSY | "Family" — max 2 accounts. Twins/triplets exception. | Notification |

**Consequence:** A joint family of 8 may be "1 family" under MGNREGA but "3 families" under PMAY. The engine must ask for household composition and apply scheme-specific definitions.

### 2.4 Income Verification is Theatre

| Aspect | Problem |
|---|---|
| **Affected schemes** | PMAY-U (income slabs), PMMVY (₹8L cap), APY (tax-payer exclusion) |
| **Root cause** | Most schemes accept self-declaration. No standardized cross-verification. |
| **Consequence for engine** | Must accept user-reported income at face value. Flag: "Income is self-declared for this scheme. Misreporting may lead to disqualification." |
| **Confidence impact** | No penalty for income field itself, but add advisory warning to output. |

### 2.5 Urban-Rural Boundary Cases

| Aspect | Problem |
|---|---|
| **Affected schemes** | MGNREGA (rural only), PMAY-U (urban only), PM SVANidhi (urban only), PMAY-G (rural only) |
| **Root cause** | Peri-urban areas reclassified during census cycles. Administrative classification may not match ground reality. |
| **Consequence for engine** | Must ask for administrative classification, not self-perception. Flag when user reports peri-urban location. |
| **Confidence impact** | -10% when location is peri-urban or recently reclassified. |

---

## 3. Scheme-Specific Ambiguities (Detailed)

### 3.1 PM-KISAN: Land Ceiling Contradiction

| Source | Claim |
|---|---|
| Wikipedia / pre-2019 sources | 2-hectare ceiling on landholding |
| Official pmkisan.gov.in (post-2019) | "All land-holding farmer families" — no ceiling mentioned |
| **Resolution status** | Unresolved. Scheme was expanded in Feb 2019, but old sources still circulate. |
| **Engine behavior** | Accept any landholding > 0 acres. Flag: "Some sources cite a 2-hectare cap. Verify with local agriculture office." |

### 3.2 PM-KISAN: Tenant Farmer Exclusion

Tenant farmers (cultivate land they don't own) are explicitly excluded. But sharecroppers operating on verbal agreements — status ambiguous. Engine disqualifies if `land_ownership = 0`, with explanation.

### 3.3 PMJAY: Age 70+ Expansion Scope

Added in 2024: all citizens 70+ eligible "regardless of economic status." Literal reading includes billionaires. No income gate mentioned. Engine treats age 70+ as unconditionally eligible for PMJAY, with note about the expansion.

### 3.4 PMAY-U: CLSS Discontinuation

Credit Linked Subsidy Scheme valid until March 2022. PMAY-U 2.0 launched with different verticals (BLC/AHP/ISSR). Engine evaluates current PMAY-U 2.0 verticals, flags CLSS as expired.

### 3.5 IGNDPS: Disability Threshold — 80% vs 40%

| Source | Threshold |
|---|---|
| NSAP official guidelines | 80% disability |
| Multiple secondary sources, state portals | 40% disability |
| RPwD Act 2016 benchmark | 40% = "person with benchmark disability" |
| **Resolution status** | Unresolved. Central guidelines say 80%, but many states implement at 40%. |
| **Engine behavior** | Apply 80% as hard rule (conservative). If user has 40-79%, flag: "Central guideline requires 80%, but your state may accept 40%. Verify locally." |

### 3.6 APY: Former Tax Payer Ambiguity

Since Oct 2022, income tax payers barred from APY. But the rule is forward-looking — what about someone who filed ITR in one year, then income dropped? Official notification says "is or has been an income-tax payer" — which implies permanent disqualification once you've ever filed. Engine applies strict interpretation with advisory.

### 3.7 PMMVY: ₹8L Income Definition

"Annual family income below ₹8,00,000" — but:
- "Family" undefined (nuclear? joint?)
- "Net" vs "gross" unspecified
- Agricultural income included/excluded?
- How verified? Self-declaration.

Engine accepts self-reported income, applies nuclear family assumption, flags the ambiguity.

### 3.8 PM Vishwakarma: Occupation vs Caste Screening

Officially occupation-based across 18 trades. But Gram Panchayat verification step may introduce caste-based screening in practice. Engine evaluates occupation only (as per official rules), notes the ground-reality gap.

### 3.9 PM SVANidhi: Unsurveyed Vendors

Many street vendors (especially post-COVID migrants) not included in town vending surveys. Self-certification with ULB verification is an option, but ULBs vary in acceptance. Engine accepts any vending credential, flags if only self-certification.

---

## 4. Document Dependency Loops

Some documents are prerequisites for other documents, creating circular dependencies for the most marginalized citizens.

```
┌─────────────────────────────────────────────────────┐
│                 DOCUMENT DEPENDENCY GRAPH            │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Aadhaar ──────┬──> Bank Account (PMJDY) ──┐       │
│                │                            │       │
│                ├──> Ration Card ────────────┤       │
│                │                            │       │
│                └──> Mobile Number (eKYC)    │       │
│                                             │       │
│  Bank Account ─┬──> PM-KISAN DBT           │       │
│                ├──> MGNREGA wages           │       │
│                ├──> PMUY DBT                │       │
│                ├──> PMMVY DBT               │       │
│                ├──> APY enrollment          │       │
│                ├──> PMSBY enrollment         │       │
│                └──> PMJJBY enrollment        │       │
│                                             │       │
│  BPL Card ─────┬──> IGNOAPS                │       │
│  (state-issued)├──> IGNWPS                  │       │
│                ├──> IGNDPS                  │       │
│                └──> NFBS                    │       │
│                                             │       │
│  SECC 2011 ────┬──> PMJAY                  │       │
│  (no re-survey)└──> PMUY (partial)          │       │
│                                             │       │
│  Land Records ────> PM-KISAN               │       │
│                                             │       │
│  Disability ──────> IGNDPS                  │       │
│  Certificate       (40% or 80%?)            │       │
│                                             │       │
│  Vending Cert ────> PM SVANidhi            │       │
│  (ULB-issued)                               │       │
│                                             │       │
│  GP Verification ──> PM Vishwakarma         │       │
│                                             │       │
│  ⚠️ CRITICAL LOOP:                          │       │
│  Aadhaar → Bank → Scheme enrollment         │       │
│  But: Aadhaar requires address proof         │       │
│  (ration card often used)                    │       │
│  And: ration card requires family ID proof   │       │
│  (Aadhaar often used)                        │       │
│                                             │       │
│  People without ANY document face a          │       │
│  bootstrapping problem.                      │       │
└─────────────────────────────────────────────────────┘
```

**Engine behavior:** When a user lacks foundational documents (Aadhaar, bank account), the engine should recommend PMJDY first (most lenient ID requirements), then use that as a stepping stone.

---

## 5. Conflict Matrix — Overlapping/Contradictory Eligibility

| Scheme A | Scheme B | Nature | Detail |
|---|---|---|---|
| PMJDY (RuPay ₹2L) | PMSBY (₹2L for ₹20/yr) | Overlap | Same accidental death cover. Citizen may unknowingly pay for coverage they already have free. |
| PMAY-Urban | PMAY-Gramin | Mutual exclusion | Urban-rural boundary disputes create gaps where neither applies. |
| PM Vishwakarma | MUDRA | Overlap | Both provide micro-credit to small businesses. No official bar on dual enrollment. |
| PMMVY | State maternity schemes | Undefined stacking | Whether central + state benefits can be stacked is not defined. |
| APY | NPS | Mutual exclusion | Same person cannot enroll in both. |
| IGNWPS | IGNOAPS | Sequential | Widow transitions to old-age pension at 60. Administrative handoff process unclear. |
| PM-KISAN | State farmer schemes | Stacking allowed | Rythu Bandhu, KALIA etc. can stack on top of PM-KISAN. |
| PMJAY | State health schemes | Parallel | Aarogyasri (Telangana), MJPJAY (Maharashtra) etc. run alongside. Top-up possible. |

---

## 6. Ambiguity Weights for Confidence Scoring

These weights feed directly into `engine/confidence.py`.

| Ambiguity Type | Weight (penalty) | Rationale |
|---|---|---|
| BPL status unverified | -20 | No national standard; state variation makes self-report unreliable |
| SECC enrollment unknown | -15 | 15-year-old data; match between current profile and SECC listing uncertain |
| Family definition mismatch | -10 | Scheme-specific; could change eligibility determination |
| Urban-rural boundary | -10 | Administrative classification may not match reality |
| Income self-declared (no verification) | -5 | Advisory only; most schemes accept self-declaration |
| Document dependency unresolved | -10 | User may qualify but cannot apply without prerequisite documents |
| Disability threshold ambiguous | -15 | 80% vs 40% directly determines eligibility for IGNDPS |
| Occupation verification subjective | -10 | GP-level screening may differ from official criteria |
| Scheme version/status unclear | -5 | CLSS expired, PMMVY restructured — current rules may differ |
| Land ceiling contradictory | -10 | Directly affects PM-KISAN eligibility for large landholders |

---

## 7. Clarifying Questions Triggered by Ambiguity

When the engine encounters an ambiguous field, it generates targeted clarifying questions:

| Ambiguous Field | Clarifying Question(s) |
|---|---|
| BPL status | "Do you have a BPL ration card? What type — Antyodaya (AAY) or Priority (PHH)? Which state issued it?" |
| SECC 2011 | "Have you checked your name on the Ayushman Bharat beneficiary list at mera.pmjay.gov.in?" |
| Family composition | "How many people live in your household? Are there married adult children living with you?" |
| Urban/rural | "What is the official classification of your area — municipal corporation/nagar palika (urban) or gram panchayat (rural)?" |
| Income | "What is your household's total annual income from all sources? Do you or anyone in your family file income tax returns?" |
| Land ownership | "Do you own agricultural land in your name or family name? How many acres/hectares?" |
| Disability percentage | "Do you have an official disability certificate? What percentage disability is recorded on it?" |
| Occupation (Vishwakarma) | "Which specific trade do you practice? Is this your primary livelihood? Are you employed by any company or do you work independently?" |
| Vending status (SVANidhi) | "Do you have a vending certificate or letter from the municipal body? Were you included in the town vending survey?" |
| Tenant vs owner (PM-KISAN) | "Do you own the land you farm, or do you lease/rent it from someone else?" |

---

*This ambiguity map is consumed by `engine/confidence.py` for penalty weights and by `interface/prompts.py` for clarifying question generation. It is a living document — update when new contradictions are discovered during adversarial testing.*
