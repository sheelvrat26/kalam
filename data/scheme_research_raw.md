# Central Government Welfare Schemes: Raw Research Data

**Source:** Stochastic-consensus research agent (April 2026)
**Status:** Pre-researched. MUST be verified against official sources before use in the engine.
**Sources used:** pmkisan.gov.in, pmjay.gov.in, Wikipedia (scheme articles), pmmvy.wcd.gov.in, samagra.education.gov.in, ClearTax, official scheme portals

---

## 1. PM Kisan Samman Nidhi

**Ministry:** Ministry of Agriculture & Farmers' Welfare

### Eligibility (Logical Rules)
```
IF (occupation = "farmer")
AND (land_ownership_acres > 0)
AND (income_tax_payer_last_year = FALSE)
AND (constitutional_office_holder = FALSE)
AND (monthly_pension >= 10000 = FALSE)
AND (professional_license [doctor/lawyer/CA/engineer/architect] = FALSE)
AND (institutional_landholder = FALSE)
AND (regular_govt_employee = FALSE)
THEN eligible
```

### AMBIGUITY: Land Ceiling
Wikipedia states "landowners only" with up to 2 hectares cap. Official website states "all land-holding farmer families" without explicit hectare cap — scheme was expanded in 2019 to all farmers. Two sources conflict on whether 2-hectare limit still applies.

### AMBIGUITY: Tenant Farmers
Tenant farmers explicitly excluded (own no land) — stated on Wikipedia but not prominently on official portal.

### Required Documents
- Aadhaar card (mandatory for eKYC)
- Land records / Khasra-Khatauni
- Bank account details (for DBT)
- Mobile number (for OTP-based eKYC)

### Application Channel
- Self-registration at pmkisan.gov.in
- Common Service Centre (CSC)
- State/UT government portals

### Benefit: ₹6,000/year in 3 installments of ₹2,000 each (DBT)

### Prerequisites: Bank account (PMJDY acceptable), Aadhaar linkage

### Overlaps: State schemes (Rythu Bandhu, KALIA) also cover farmers; no mandatory enrollment restriction but beneficiaries may stack benefits.

---

## 2. MGNREGA

**Ministry:** Ministry of Rural Development

### Eligibility (Logical Rules)
```
IF (urban_rural = "rural")
AND (age >= 18)
AND (willing_to_do_unskilled_manual_work = TRUE)
THEN eligible
```
No income, caste, gender, or BPL restriction. All adult rural household members qualify.

### AMBIGUITY: "Adult member of household"
Defined as 18+ but whether adult members living separately still claim under same household is unclear.

### AMBIGUITY: Peri-urban
Whether semi-urban/peri-urban residents classified as rural under administrative boundaries qualify is state-specific.

### AMBIGUITY: Practice vs entitlement
Average actual employment is ~45 days vs 100-day guarantee. No mechanism compels states to provide full 100 days.

### Required Documents: Aadhaar card, photograph, application to Gram Panchayat
### Application Channel: Gram Panchayat (in writing), job card issued within 15 days
### Benefit: 100 days guaranteed wage employment/household/year. ₹204-₹331/day (state-dependent). Unemployment allowance if work not provided within 15 days.
### Prerequisites: None mandatory. Aadhaar for DBT wage payment.

---

## 3. Ayushman Bharat (PMJAY)

**Ministry:** Ministry of Health and Family Welfare / National Health Authority

### Eligibility (Logical Rules)
```
IF (SECC_2011_deprivation_criteria_met = TRUE)
   Rural: D1-D7 deprivation categories
   Urban: 11 occupational categories per SECC 2011
OR (age >= 70)  [added 2024 — regardless of income]
THEN eligible
```

**SECC Rural Deprivation (D1-D7):**
- D1: One room, kuccha walls/roof
- D2: No adult member 16-59
- D3: Female-headed, no adult male 16-59
- D4: Disabled member, no able-bodied adult
- D5: SC/ST households
- D6: No literate adult above 25
- D7: Landless + manual casual labour

**SECC Urban 11 Occupations:** ragpicker, beggar, domestic worker, street vendor, construction worker, plumber/mason/painter, washerman/chowkidar, home-based worker, cobbler/handicraft, transport worker, sweeper/sanitation worker

### CRITICAL AMBIGUITY: SECC 2011 Staleness
Data is 15+ years old. No re-survey done. Families that moved out of poverty still listed; families that fell into poverty post-2011 excluded.

### AMBIGUITY: No Income Threshold
Eligibility is purely SECC-based, NOT income-based. Contradicts common public understanding.

### AMBIGUITY: 70+ Expansion
"Regardless of economic status" — does a billionaire aged 70 qualify? Official language says yes.

### Required Documents: Aadhaar, ration card (for SECC identification), mobile number
### Application Channel: beneficiary.nha.gov.in, CSC, Ayushman Mela, empaneled hospitals
### Benefit: ₹5 lakh/year per family for secondary/tertiary hospitalization. Pre-existing conditions covered from day 1.
### Prerequisites: None mandatory. Aadhaar linkage required.
### Overlaps: CGHS (govt employees) operates separately. State schemes (Aarogyasri) run parallel.

---

## 4. PMAY (Urban)

**Ministry:** Ministry of Housing & Urban Affairs

### Eligibility (Logical Rules)
```
IF (urban_rural = "urban")
AND (own_house_anywhere_in_india = FALSE for all family members)
AND (previously_received_housing_subsidy = FALSE)
THEN check income_category:
  EWS: annual_income <= 300000 -> subsidy 6.5% on loan up to ₹6L
  LIG: annual_income 300001-600000 -> subsidy 6.5%
  MIG-I: annual_income 600001-1200000 -> subsidy 4%
  MIG-II: annual_income 1200001-1800000 -> subsidy 3%
```

### AMBIGUITY: CLSS Status
CLSS (Credit Linked Subsidy) was valid until March 2022. Current PMAY-U 2.0 focuses on BLC/AHP/ISSR. Operational status unclear.

### AMBIGUITY: "Family" Definition
Husband, wife, unmarried children. Adult married children = separate family.

### AMBIGUITY: Income Verification
Self-declaration accepted. No standard verification mechanism across states.

### Required Documents: Aadhaar (all adult family members), income proof/affidavit, bank account, self-declaration of no existing pucca house
### Application Channel: pmaymis.gov.in, CSC, Urban Local Body
### Benefit: Interest subsidy 3-6.5% for 20 years; BLC up to ₹1.5L; AHP ₹1.5L; ISSR ₹1L
### Prerequisites: Bank account, Aadhaar linkage
### Overlaps: PMAY-G (Gramin) separate for rural. Urban-rural boundary disputes create gaps.

---

## 5. PM Ujjwala Yojana 2.0

**Ministry:** Ministry of Petroleum & Natural Gas

### Eligibility (Logical Rules)
```
IF (gender = "female")
AND (age >= 18)
AND (bpl_status = TRUE OR belongs_to_priority_category = TRUE)
AND (no_existing_LPG_connection_in_household = TRUE)
THEN eligible

Priority categories: SECC households, SC/ST, PMAY-G beneficiaries,
Antodaya Anna Yojana, forest dwellers, MBC, tea garden workers, river island dwellers
```

### AMBIGUITY: "BPL" Definition
No uniform national BPL income threshold. Varies by state. Official site refers to SECC and ration card categories.

### AMBIGUITY: PMUY 1.0 vs 2.0
Who was excluded from 1.0 and eligible for 2.0 not clearly defined beyond "left out families."

### Required Documents: Aadhaar, ration card OR self-declaration (migrants can self-declare), bank account, photograph
### Application Channel: LPG distributor, mylpg.in
### Benefit: Free LPG connection + ₹300/cylinder subsidy (up to 12/year via DBT)
### Prerequisites: Bank account (PMJDY acceptable), Aadhaar

---

## 6. PM Jan Dhan Yojana (PMJDY)

**Ministry:** Ministry of Finance

### Eligibility (Logical Rules)
```
IF (age >= 10)  [minors 10+ with guardian]
AND (indian_citizen = TRUE)
THEN eligible for zero-balance savings account
```
No income limit. No BPL requirement. Universal.

### AMBIGUITY: Overdraft Eligibility
"Satisfactory operations" not defined by standard metric. Left to bank discretion.

### Required Documents: Aadhaar (preferred); alternatives: Voter ID, driving license, PAN, passport, NREGA job card
### Application Channel: Any bank branch, Business Correspondent
### Benefit: Zero-balance account, RuPay debit card with ₹2L accidental insurance, overdraft up to ₹10,000
### Prerequisites: None (IS the prerequisite for other DBT schemes)
### Overlaps: RuPay card provides ₹2L free accidental insurance — same as PMSBY (₹20/year). Double coverage possible.

---

## 7. Atal Pension Yojana (APY)

**Ministry:** Ministry of Finance / PFRDA

### Eligibility (Logical Rules)
```
IF (age >= 18 AND age <= 40)
AND (bank_account_status = "active")
AND (income_tax_payer = FALSE)  [mandatory exclusion since Oct 2022]
AND (not_member_of_statutory_social_security_scheme = TRUE)
THEN eligible
```

### AMBIGUITY: Income Tax Threshold
From Oct 2022, income tax payers barred entirely. But: what if someone filed one year then income dropped below threshold?

### AMBIGUITY: "Statutory social security scheme"
EPF/EPS/NPS covered. State-level schemes? Unclear.

### Required Documents: Aadhaar, mobile number, bank account
### Application Channel: Bank branch, online banking, India Post
### Benefit: Guaranteed pension ₹1,000-₹5,000/month at age 60. Contribution depends on entry age.
### Prerequisites: Savings bank account (PMJDY acceptable)

---

## 8. PM Suraksha Bima Yojana (PMSBY)

**Ministry:** Ministry of Finance

### Eligibility (Logical Rules)
```
IF (age >= 18 AND age <= 70)
AND (bank_account_status = "active")
THEN eligible
```
No income limit. No BPL requirement.

### AMBIGUITY: NRI eligibility included in some sources but claim modality unclear
### AMBIGUITY: "Partial permanent disability" — loss of use in one eye/hand/foot not medically defined in public documents

### Required Documents: Bank account with auto-debit consent, Aadhaar
### Application Channel: Bank branch, net banking
### Benefit: ₹2L accidental death/disability cover at ₹20/year premium
### Prerequisites: Savings bank account

---

## 9. PM Jeevan Jyoti Bima Yojana (PMJJBY)

**Ministry:** Ministry of Finance

### Eligibility (Logical Rules)
```
IF (age >= 18 AND age <= 50)
AND (bank_account_status = "active")
AND (aadhaar_linked_to_bank = TRUE)
THEN eligible
```
Coverage renewable until age 55 for those enrolled before 50.

### AMBIGUITY: Suicide coverage not explicitly excluded (unlike PMSBY)
### AMBIGUITY: Premium — originally ₹330/year, raised to ₹436 in 2022. Some sources cite old figure.

### Required Documents: Bank account with auto-debit, Aadhaar, nomination form
### Application Channel: Bank branch, net banking
### Benefit: ₹2L life cover (any cause of death) at ₹436/year
### Prerequisites: Savings bank account
### Overlaps: Complementary to PMSBY (accident only). Can hold both.

---

## 10. Sukanya Samriddhi Yojana (SSY)

**Ministry:** Ministry of Finance

### Eligibility (Logical Rules)
```
IF (gender_of_child = "female")
AND (age_of_girl <= 10)
AND (opener = "parent OR legal_guardian")
AND (accounts_per_family <= 2)  [exceptions: twins/triplets allow 3]
THEN eligible
```

### AMBIGUITY: Grace period — some sources say girl up to 11 years old. Not confirmed by official notification.
### AMBIGUITY: NRI — account must be closed if girl becomes NRI. No grace period specified.
### AMBIGUITY: "Legal guardian" — adoptive parents included? Unclear.

### Required Documents: Birth certificate of girl, identity/address proof of parent/guardian
### Application Channel: Post offices, authorized bank branches
### Benefit: 8.2% p.a. interest (revised quarterly). Maturity 21 years. Min deposit ₹250/year, max ₹1.5L/year. EEE tax status.
### Prerequisites: None

---

## 11. PM Matru Vandana Yojana (PMMVY)

**Ministry:** Ministry of Women & Child Development

### Eligibility (Logical Rules)
```
IF (gender = "female")
AND (age >= 18)
AND (pregnant_or_lactating = TRUE)
AND (NOT govt_employee_with_paid_maternity_leave)
AND (
    caste_category IN [SC, ST]
    OR disability_status >= 40%
    OR ration_card_type = "BPL"
    OR enrolled_in_PMJAY = TRUE
    OR has_e_Shram_card = TRUE
    OR enrolled_in_PM_Kisan = TRUE
    OR has_MGNREGA_job_card = TRUE
    OR annual_income < 800000
    OR occupation IN [AWW, AWH, ASHA]
    OR has_NFSA_ration_card = TRUE
)
THEN eligible
```

### AMBIGUITY: ₹8L income limit — "net family income" with no definition of "family" or "net"
### AMBIGUITY: Private sector employees with maternity benefits — excluded or not? Unclear.
### AMBIGUITY: Two conflicting benefit structures found (old PMMVY 1.0 vs restructured 2.0)

### Benefit: First child = ₹5,000 (₹3,000 + ₹2,000); Second child (if girl) = ₹6,000
### Required Documents: Aadhaar, bank account, MCP card, ANC records, birth certificate
### Application Channel: pmmvy.wcd.gov.in, Anganwadi Centre
### Prerequisites: PMJDY bank account, Aadhaar

---

## 12. National Social Assistance Programme (NSAP)

**Ministry:** Ministry of Rural Development

### 12A. IGNOAPS (Old Age Pension)
```
IF (age >= 60)
AND (bpl_status = TRUE OR "destitute")
THEN eligible
  Age 60-79: ₹200/month (central) + state contribution
  Age 80+: ₹500/month (central) + state contribution
```

### 12B. IGNWPS (Widow Pension)
```
IF (marital_status = "widow")
AND (age >= 40 AND age <= 59)
AND (bpl_status = TRUE)
THEN eligible for ₹300/month (central) + state
```

### 12C. IGNDPS (Disability Pension)
```
IF (age >= 18 AND age <= 59)
AND (disability_status >= 80%)  [AMBIGUITY: some sources say 40%]
AND (bpl_status = TRUE)
THEN eligible for ₹300/month (central) + state
```

### 12D. NFBS (Family Benefit)
```
IF (primary_breadwinner_death = TRUE)
AND (age_of_deceased >= 18 AND age <= 59)
AND (bpl_status = TRUE)
THEN eligible for ₹20,000 one-time
```

### CRITICAL AMBIGUITY: Central amounts are ₹200-₹500/month. Effective benefit depends entirely on state top-up (₹0 to ₹1,800). Massive inter-state inequality.
### AMBIGUITY: BPL definition varies by state. "Destitute" not quantitatively defined.
### AMBIGUITY: IGNDPS disability threshold — 80% vs 40%. Needs verification.
### AMBIGUITY: IGNWPS to IGNOAPS transition at age 60 — administrative process unclear.

### Required Documents: Aadhaar, BPL certificate/ration card, age proof, disability certificate (IGNDPS), death certificate (IGNWPS/NFBS)
### Application Channel: Gram Panchayat, Block Development Office, state portals
### Prerequisites: BPL designation (state-administered)

---

## 13. PM Vishwakarma

**Ministry:** Ministry of MSME

### Eligibility (Logical Rules)
```
IF (occupation IN [18_traditional_trades])
AND (age >= 18)
AND (not_in_formal_employment = TRUE)
AND (family_member_not_already_enrolled = TRUE)
THEN eligible
```

18 Trades: Carpenter, Boat Maker, Armourer, Blacksmith, Hammer/Tool Kit Maker, Locksmith, Goldsmith, Potter, Sculptor, Cobbler, Mason, Basket/Mat/Broom Maker, Doll/Toy Maker, Barber, Garland Maker, Washerman, Tailor, Fishing Net Maker

### AMBIGUITY: "Family" = husband, wife, minor children. Adult sons in same household practicing same trade — unclear.
### AMBIGUITY: "Not in formal employment" — wage threshold or contractual status not defined.
### AMBIGUITY: Occupation-based not caste-based officially, but GP-level verification may apply caste screening.

### Required Documents: Aadhaar, mobile number, bank account, ration card/family ID, GP verification
### Application Channel: pmvishwakarma.gov.in, CSC
### Benefit: Training stipend ₹500/day, toolkit ₹15,000, collateral-free loan ₹1L (Stage 1) then ₹2L (Stage 2) at 5%
### Prerequisites: Bank account, Aadhaar

---

## 14. PM SVANidhi

**Ministry:** Ministry of Housing & Urban Affairs

### Eligibility (Logical Rules)
```
IF (occupation = "street_vendor")
AND (urban_rural = "urban")
AND (has_vending_certificate OR ULB_recommendation OR surveyed_in_vendor_survey OR self_certified_with_ULB_verification)
THEN eligible
```

### AMBIGUITY: "Street vendor" — hawker vs vendor distinctions inconsistent across cities
### AMBIGUITY: Many vendors not in ULB surveys (especially post-COVID migrants)
### AMBIGUITY: Stage 2/3 loan amounts — some sources cite old pre-2022 figures

### Required Documents: Aadhaar, mobile, bank account, vending certificate/ULB letter
### Application Channel: pmsvanidhi.mohua.gov.in, lending institutions, CSC
### Benefit: Working capital loans ₹10K/₹20K/₹50K at 7% with 7% subsidy (near-zero cost). Digital transaction incentive up to ₹1,200/year.
### Prerequisites: Bank account, Aadhaar

---

## 15. Samagra Shiksha Abhiyan

**Ministry:** Ministry of Education

### Eligibility (Logical Rules)
```
IF (student_in_govt_or_aided_school AND class_pre_primary_to_12)
THEN beneficiary of school-level interventions

IF (child_with_special_needs = TRUE) THEN ₹3,500/year + inclusive education

IF (girl_in_KGBV = TRUE) THEN residential schooling (Classes 6-12)

IF (out_of_school_child AND age <= 14) THEN bridge courses
```

Note: This is institutional/supply-side. Individuals don't "apply" — benefits flow through school enrollment.

### AMBIGUITY: Pre-primary (ECCE) coverage varies heavily by state
### AMBIGUITY: "Aided school" — private unaided NOT covered
### AMBIGUITY: Uniform entitlement — states vs central norm inconsistent

### Application Channel: School enrollment (automatic), KGBV via District Education Officer
### Benefit: Uniforms ₹600/year, free textbooks, CWSN ₹3,500/year, KGBV residential + ₹1,500/quarter
### Prerequisites: School enrollment, Aadhaar for DBT

---

## Cross-Scheme Analysis

### Prerequisite Chain
```
PMJDY -> [PMSBY, PMJJBY, APY, PM-KISAN DBT, PMMVY DBT, MGNREGA wages, PMUY DBT]
Aadhaar -> [All schemes]
BPL status -> [IGNOAPS, IGNWPS, IGNDPS, PMUY (partial)]
SECC 2011 -> [PMJAY, PMAY-G]
```

### Major Cross-Scheme Ambiguities
1. **BPL definition:** No single national standard. SECC 2011 differs from state BPL lists. A family can be on one list but not another.
2. **Income verification:** Most rely on self-declaration. No standard cross-verification.
3. **SECC 2011 staleness:** 15 years old. Excludes newly poor, includes newly non-poor.
4. **"Family" definition:** Varies — nuclear vs joint, individual vs household.
5. **Urban-rural boundary:** Peri-urban areas classified differently across schemes.

### Scheme Conflicts
| Scheme A | Scheme B | Conflict |
|---|---|---|
| PMJDY RuPay insurance (₹2L free) | PMSBY (₹2L for ₹20) | Same benefit, double-dipping possible |
| PMAY-Urban | PMAY-Gramin | Mutually exclusive by residence; boundary disputes |
| PM Vishwakarma | MUDRA | Overlapping micro-credit, no bar on dual enrollment |
| PMMVY | State maternity schemes | Stacking rules undefined |
| APY | NPS | Same person cannot be in both |
