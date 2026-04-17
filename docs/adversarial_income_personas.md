# Adversarial Personas: Income & Economic Contradiction Profiles

**Focus:** People whose economic status is genuinely ambiguous — farmers with land but no income, cash earners with no proof, crossed thresholds, joint vs individual income, seasonal variation, revenue/profit confusion.

**Why this matters:** Most scheme disqualification (PM-KISAN, APY, PMAY, PMMVY) hinges on income. But income in India's informal economy is not a number — it's a story. These profiles stress-test whether the engine flags ambiguity instead of producing false confidence.

---

### Persona 1: The Crop-Failed Landowner

**Raw user input (as they would actually type/say, in Hinglish):**
> "Mera naam Ramswaroop hai. Main kisaan hoon, 2 acre zameen hai apne naam par. Is saal barish nahi hui to fasal barbad ho gayi. Koi income nahi hui is saal, ulta karz chad gaya. Kya mujhe PM kisan milega? Aur koi aur scheme bhi hai kya? Income zero hai abhi."

**Parsed profile (what the system would try to extract):**
- Name: Ramswaroop
- Age: Not stated
- Gender: Male (implied)
- Location (state/district/urban-rural): Not stated, rural (implied farmer)
- Occupation: Farmer
- Monthly/Annual income: Self-reported ₹0 (this year only — crop failure)
- Family composition: Not stated
- Land ownership: 2 acres (owned, in his name)
- Caste category: Not stated
- Documents available: Not stated
- Bank account: Not stated
- Existing schemes: None mentioned
- Other relevant info: Debt mentioned; zero income is crop-failure-specific, not chronic

**Why this persona is adversarial:**
- Income is **genuinely zero this year** but that is not a permanent condition — PM-KISAN income disqualification is about IT-filing, not annual income. A system that interprets "income = 0" as either guaranteed eligibility or guaranteed ineligibility both produces wrong outputs.
- The system cannot know if this person filed income tax in the **previous** assessment year (when crops may have succeeded). PM-KISAN's exclusion criterion is prior-year IT filing, not current income.
- Age, caste, bank account status, and prior IT history are all missing — the system has 2 hard fields (landowner, farmer) and nothing else. High confidence is unjustifiable.

**Expected system behavior:**
- PM-KISAN: INSUFFICIENT_DATA — land ownership confirmed, farmer confirmed, but `income_tax_payer` (last assessment year) unknown. Do NOT say eligible. Ask: "Kya aapne pichhle saal income tax bhara tha?"
- APY: INSUFFICIENT_DATA — age unknown, tax status unknown.
- MGNREGA: INSUFFICIENT_DATA — rural likely, age unknown.
- System should NOT conflate "no income this year" with "never files taxes." Flag the distinction explicitly.
- Gap analysis: Suggest PMJDY if bank account unknown. Note MGNREGA as potential drought-relief fallback.

---

### Persona 2: The Cash-Rich Vegetable Seller

**Raw user input (as they would actually type/say, in Hinglish):**
> "Haan ji, main subzi bechta hoon, thela lagata hoon sabzi mandi ke bahar. Kaafi achha chal raha hai, 700-800 roz ka nikal jaata hai. Lekin koi slip nahi, koi receipt nahi. Cash mein hi sab hota hai. Ration card hai, BPL waala purana. Kya main koi loan scheme ke liye apply kar sakta hoon? PM svanidhi ka suna tha."

**Parsed profile (what the system would try to extract):**
- Name: Not stated
- Age: Not stated
- Gender: Male (implied)
- Location (state/district/urban-rural): Urban (sabzi mandi, thela)
- Occupation: Street vendor (vegetable seller)
- Monthly/Annual income: ~₹700-800/day cash → ~₹21,000-24,000/month → ~₹2.5-2.9L/year (user's own calculation)
- Family composition: Not stated
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: BPL ration card (old)
- Bank account: Not stated
- Existing schemes: None mentioned
- Other relevant info: No formal income proof; income is higher than typical BPL classification implies

**Why this persona is adversarial:**
- PM SVANidhi requires urban street vendor status + ULB vending certificate or survey listing — **not** income proof. But most vendors assume they need income proof and give inaccurate income numbers.
- His self-reported income (₹700-800/day) makes him **ineligible** for PMAY-Urban EWS/LIG (>₹3L/year) but the threshold still needs verification against family vs individual income.
- BPL ration card is **old** — may not reflect SECC 2011 classification. PMJAY eligibility depends on SECC enrollment, not BPL card status.
- A naive system might see "BPL card + street vendor + low formal income" and output high confidence across multiple schemes. The actual eligibility gating is different for each.

**Expected system behavior:**
- PM SVANidhi: LIKELY ELIGIBLE — occupation matches, urban confirmed. Missing: vending certificate/ULB survey listing. Ask: "Kya aapke paas ULB ka vending certificate hai ya vendor survey mein naam aaya tha?"
- PMJDY: LIKELY ELIGIBLE — near-universal, ask for bank account status.
- PMJAY: INSUFFICIENT_DATA — BPL card present but SECC 2011 enrollment unconfirmed. Ask: "Kya aapka naam Ayushman Bharat mein hai? beneficiary.nha.gov.in pe check kar sakte hain."
- Do NOT say PMJAY = eligible just because BPL card exists. BPL card ≠ SECC enrollment.
- Flag income ambiguity: cash income cannot be verified; system should note this for APY (tax gate) and PMAY income slabs.

---

### Persona 3: The Joint Family Income Trap

**Raw user input (as they would actually type/say, in Hinglish):**
> "Mere pita retired sarkari naukri wale hain, 18000 pension aati hai unhe. Main bhi kaam karta hoon, 10-12 hazar mahina milta hai private job mein. Hum saath rehte hain, ek hi ghar mein. Meri shaadi ho gayi hai, bachha bhi hai. Ghar banana chahta hoon, PMAY ke liye apply kiya lekin unhone bola aap eligible nahi. Kyun nahi hoon?"

**Parsed profile (what the system would try to extract):**
- Name: Not stated
- Age: Not stated (adult, married, has child)
- Gender: Male (implied)
- Location (state/district/urban-rural): Likely urban (private job context)
- Occupation: Private sector employee (informal)
- Monthly/Annual income: Individual — ₹10,000-12,000/month (₹1.2-1.44L/year); Household — ₹28,000-30,000/month (₹3.4-3.6L/year, including father's pension)
- Family composition: Joint family — self, spouse, child, retired father (at minimum)
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: Not stated
- Bank account: Implied (private job)
- Existing schemes: Father presumably on CGHS/state pension
- Other relevant info: PMAY rejection has already occurred; reason unknown

**Why this persona is adversarial:**
- PMAY-Urban defines "family" as husband + wife + unmarried children. Under this definition, this person's **individual household income is ₹1.2-1.44L/year — well within EWS** (≤₹3L). But if the ULB counted his father's pension in the household income calculation, the combined ₹3.5L/year tips into LIG.
- The scheme's "no pucca house" criterion may have been violated — if the father owns the house they all live in, it's ambiguous whether the son has a "pucca house."
- The rejection reason is unknown — the system must surface multiple possible disqualification paths without knowing which one triggered.
- Father's pension from government service is a separate scheme; stacking rules do not apply here but the system might incorrectly flag them.

**Expected system behavior:**
- PMAY-Urban: AMBIGUOUS — eligibility depends on which family definition was applied. Ask: "Kya aapke pita ji ke naam par ghar hai? Aur kya aapka naam unke ghar mein hai?"
- System should explain the PMAY family definition explicitly: "PMAY mein family sirf aap, aapki wife, aur unmarried bacche hote hain. Aapke pita alag family unit hain."
- Clarify "no pucca house" criterion — ask if anyone in the nuclear family unit owns a house.
- Do NOT confirm eligibility without knowing house ownership status.
- If applicable, suggest checking rejection letter for the actual disqualification code.

---

### Persona 4: The Seasonal Sugarcane Cutter

**Raw user input (as they would actually type/say, in Hinglish):**
> "Hum log UP se hain. 6 mahine Gujarat mein ganne kaatne jaate hain, 6 mahine ghar par hote hain. Wahan kaam milta hai toh milta hai, nahi milta toh nahi. Ek season mein shayad 40-50 hazar nikal jaata hai. Baaki 6 mahine kuch khaas nahi. Total milake ek lakh se upar to hoga hi nahi. Kya main MGNREGA ka card bana sakta hoon? Aur pension ki koi scheme hai kya?"

**Parsed profile (what the system would try to extract):**
- Name: Not stated
- Age: Not stated
- Gender: Male (implied)
- Location (state/district/urban-rural): Dual — UP (home, rural) + Gujarat (work, 6 months)
- Occupation: Seasonal agricultural worker (sugarcane cutting)
- Monthly/Annual income: ₹40,000-50,000 for 6-month season → ~₹7,000-8,000/month annualized; ₹0 during off-season
- Family composition: Not stated (likely family stays in UP while he migrates)
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: Not stated
- Bank account: Likely in UP
- Existing schemes: None mentioned
- Other relevant info: Interstate migrant; income is seasonal, not monthly

**Why this persona is adversarial:**
- MGNREGA entitlement is per **household**, registered at the Gram Panchayat of **domicile**. If he's in Gujarat 6 months, his UP Gram Panchayat may not provide work when he returns, and he can't claim MGNREGA in Gujarat as a migrant.
- APY income-tax gate: his annual income (~₹50,000) is nowhere near tax threshold. But the system needs to ask about IT-filing history, not just current income.
- Income is seasonal — annualizing daily averages produces a misleading number. ₹50,000 in 6 months sounds different from ₹4,167/month but is the same. Systems that ask "monthly income" will get inaccurate data from seasonal workers.
- His domicile (UP) vs work location (Gujarat) creates ambiguity for any scheme that requires address-based registration.

**Expected system behavior:**
- MGNREGA: AMBIGUOUS — rural domicile in UP likely qualifies, but physical presence required for work allocation. Ask: "Aap UP mein kab wapas aate hain? Kya aapka naam UP ke gaon mein voter list ya ration card mein hai?"
- APY: LIKELY ELIGIBLE — low income, likely non-IT-filer. But ask age (must be 18-40) and confirm bank account.
- Do NOT ask "monthly income" — ask "ek saal mein kitna kamate hain" and note it's seasonal.
- Flag that migrant workers often face registration barriers for domicile-linked schemes — acknowledge this as a known gap, not an engine error.

---

### Persona 5: The GST-Registered Tailor Claiming BPL

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main darzi hoon, kapde silta hoon. GST number bana liya tha ek baar, dukan ke liye. Lekin income itni nahi hai, 8-10 hazar mahina. BPL card bhi hai ghar mein. Bhai ne bola income tax wala nahi hu main, GST alag hota hai. Kya main Vishwakarma yojana le sakta hoon? Aur APY bhi chahiye tha."

**Parsed profile (what the system would try to extract):**
- Name: Not stated
- Age: Not stated
- Gender: Male (implied)
- Location (state/district/urban-rural): Not stated
- Occupation: Tailor (darzi) — a listed PM Vishwakarma trade
- Monthly/Annual income: ₹8,000-10,000/month → ₹96,000-1.2L/year
- Family composition: Not stated
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: BPL card, GST registration number
- Bank account: Implied (GST registration requires bank account)
- Existing schemes: None mentioned
- Other relevant info: Has GST number; user believes GST ≠ income tax filer (may be correct — GST turnover threshold ≠ IT threshold)

**Why this persona is adversarial:**
- GST registration and income tax filing are **legally separate**. You can have a GST number without filing income tax (GST threshold ₹20-40L; IT threshold ₹2.5-3L). At ₹1.2L/year, he is likely not an IT filer — and his brother's explanation is **correct**. But a naive system might flag GST = income tax filer and wrongly disqualify from APY/PM-KISAN.
- The contradiction "BPL card + GST registration" signals potentially outdated BPL classification or low-revenue formal business. Both states can be simultaneously true.
- PM Vishwakarma explicitly lists "tailor" as one of 18 trades — but "not in formal employment" criterion is vague. Does having a GST number count as formal employment?

**Expected system behavior:**
- PM Vishwakarma: LIKELY ELIGIBLE — tailor is a listed trade, BPL card confirms low income, GST registration alone does not constitute "formal employment." Confidence ~75%. Flag ambiguity: "GST number formal employment nahi hai, lekin aapko GP verification mein yeh bata dena hoga."
- APY: INSUFFICIENT_DATA — age unknown. If age 18-40 and confirmed non-IT-filer: LIKELY ELIGIBLE. Ask: "Aapki umar kitni hai? Kya aapne kabhi income tax return bhara hai? GST alag hota hai, IT return alag."
- Do NOT disqualify APY based on GST registration alone.
- PMSBY / PMJJBY: LIKELY ELIGIBLE — near-universal, low barrier. Surface these proactively.

---

### Persona 6: The Widow on Existing Pension Asking for More

**Raw user input (as they would actually type/say, in Hinglish):**
> "Mera pati gaye ek saal pehle. Mujhe vidhwa pension milti hai, 1200 rupya mahina. Lekin bahut kam hai, ghar nahi chalta. Sunaa hai aur bhi scheme hain — Ayushman waala aur LPG waali. Kya main woh bhi le sakti hoon jab pension milti hai? Koi roke toh nahi na?"

**Parsed profile (what the system would try to extract):**
- Name: Not stated
- Age: Not stated (widow, adult)
- Gender: Female
- Location (state/district/urban-rural): Not stated (₹1,200 suggests state top-up exists — possibly non-UP/Bihar)
- Occupation: None (widow, presumably no formal employment)
- Monthly/Annual income: ₹1,200/month (pension only) = ₹14,400/year
- Family composition: Widow, unknown dependents
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: Presumably has widow pension documentation
- Bank account: Implied (pension via DBT)
- Existing schemes: IGNWPS (widow pension) or state equivalent
- Other relevant info: Husband deceased 1 year ago; concerned about scheme stacking rules

**Why this persona is adversarial:**
- IGNWPS receipt does **not** bar her from PMJAY, PM Ujjwala, PMSBY, PMJJBY, or PMMVY. There is no universal "one scheme bars others" rule — but users routinely believe this.
- Her pension income of ₹14,400/year is far below PMMVY's ₹8L threshold — but she may not be pregnant (unknown). PMMVY requires current pregnancy.
- PMJAY eligibility is SECC-based, not income-based. Her widow status (D3 deprivation category: female-headed household with no adult male 16-59) may make her SECC-eligible — but only if she was in the 2011 survey.
- The system must correctly model that multiple scheme enrollment is **allowed and encouraged**, not a red flag.

**Expected system behavior:**
- IGNWPS: Already enrolled — note this, don't re-evaluate.
- PMJAY: AMBIGUOUS — D3 SECC category (female-headed, no adult male) is likely a match for her situation. Ask: "Kya aapka naam 2011 SECC list mein hai? Ayushman portal pe check kar sakte hain."
- PM Ujjwala: LIKELY ELIGIBLE if no existing LPG connection and BPL status confirmed. Ask: "Kya ghar mein LPG connection hai?"
- PMSBY: LIKELY ELIGIBLE (age unknown — ask). ₹20/year, near-universal.
- Explicitly state: "Widow pension lene se aap doosri scheme ke liye eligible hone se nahi rukti. Multiple schemes ek saath le sakti hain."

---

### Persona 7: The Income Threshold Crosser

**Raw user input (as they would actually type/say, in Hinglish):**
> "Pehle main cycle repair shop chalata tha, 6-7 hazar mahina. Abhi 3 mahine pehle ek NGO ne training di aur ab main AC repair bhi karne laga hoon. Ab 20-25 hazar mahina ho gaya hai. Pehle wali scheme ke liye maine apply kiya tha aur reject ho gaya. Kya abhi nahi milega? Aur koi scheme hai kya abhi ke liye?"

**Parsed profile (what the system would try to extract):**
- Name: Not stated
- Age: Not stated
- Gender: Male (implied)
- Location (state/district/urban-rural): Not stated (urban/semi-urban likely — AC repair)
- Occupation: Currently — AC repair + cycle repair; 3 months ago — cycle repair only
- Monthly/Annual income: Current ₹20,000-25,000/month (₹2.4-3L/year); 3 months ago ₹6,000-7,000/month
- Family composition: Not stated
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: Not stated
- Bank account: Not stated
- Existing schemes: Applied for unnamed scheme — rejected (reason unknown)
- Other relevant info: Income has crossed a threshold recently; income tax filing history unknown; "which scheme he applied for" is unstated

**Why this persona is adversarial:**
- At ₹2.4-3L/year current income, he is at the **EWS/LIG boundary for PMAY-Urban**. His income straddles ₹3L exactly — a ₹5,000/month variation puts him in or out of EWS.
- The "unnamed rejected scheme" is unknown — the system cannot evaluate the rejection without knowing which scheme. But users routinely describe previous rejections without naming the scheme.
- PMAY income verification is **self-declaration** — if he declared old income (₹7,000/month) he'd qualify EWS; if current income, it's borderline. This is an active fraud risk the system should flag as ambiguity, not a hard answer.
- AC repair is not one of PM Vishwakarma's 18 listed trades — only cycle repair (not even explicitly listed). This is a surface-level eligibility trap.

**Expected system behavior:**
- Ask immediately: "Pehle aapne kaunsi scheme ke liye apply kiya tha? Uska naam bata sakte hain?"
- PMAY-Urban: AMBIGUOUS — income is borderline. Flag: "Aapki income ₹3L ke aas-paas hai, jo EWS aur LIG ka boundary hai. Income ka matlab annual hona chahiye. Ek saal mein roughly kitna hoga?" Do not give a binary eligible/ineligible.
- PM Vishwakarma: Flag that AC repair is not in the 18 listed trades. Cycle repair is also not explicitly listed (closest: "hammer/tool kit maker" — no). Confidence LOW — ask for exact work description.
- APY: Ask age and IT-filing history. At ₹3L/year he is not near IT threshold but ask directly.

---

### Persona 8: The Revenue-Profit Confuser

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main kiryana dukan chalata hoon. Mahine mein 1.5-2 lakh ka maal bikta hai. Lekin usmein se 1.2-1.4 lakh toh maal ka cost hi aa jaata hai, staff bhi hai ek. Toh haath mein 10-15 hazar hi bachta hai. Income kaun si count hoti hai? Loan ke liye apply kiya tha toh unhone bola income zyada hai, reject kar diya."

**Parsed profile (what the system would try to extract):**
- Name: Not stated
- Age: Not stated
- Gender: Male (implied)
- Location (state/district/urban-rural): Not stated
- Occupation: Kirana store owner
- Monthly/Annual income: AMBIGUOUS — Revenue ₹1.5-2L/month vs Net profit ₹10,000-15,000/month. User does not know which to report.
- Family composition: Not stated
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: Not stated (may have GST if turnover >₹20L)
- Bank account: Likely yes (dukan)
- Existing schemes: None mentioned; loan application rejected
- Other relevant info: Has an employee; loan rejection history; turnover is ₹18-24L/year but profit is ₹1.2-1.8L/year

**Why this persona is adversarial:**
- This is the **defining income ambiguity** for India's informal economy: revenue vs net profit. Most scheme income thresholds don't specify which — and kirana owners often have high turnover but low margins.
- At ₹18-24L annual turnover, he is above most BPL thresholds if turnover is counted. At ₹1.2-1.8L net profit, he is well within EWS.
- His annual turnover (₹18-24L) exceeds the GST voluntary registration threshold — he may have GST without knowing his IT implications.
- The loan rejection suggests a bank assessed his income differently than he does. The engine must surface this contradiction rather than pick a side.
- PMAY income self-declaration + no standard verification = this person could legitimately declare either number. The system must ask the right question and explain what each scheme means by "income."

**Expected system behavior:**
- Before evaluating any scheme, ask: "Income schemes mein usually 'net income' (haath mein aane waala) maana jaata hai, turnover nahi. Toh aapki income ₹10,000-15,000/month maan sakte hain?"
- PMAY-Urban: At ₹1.2-1.8L/year net → EWS eligible on income. But ask house ownership.
- APY: Net income is low; not near IT threshold. LIKELY ELIGIBLE — ask age.
- PM Vishwakarma: Kirana owner is NOT one of the 18 listed Vishwakarma trades. INELIGIBLE.
- Flag explicitly: "Bank ka rejection shayad turnover ko income maan kar hua ho. PMAY income self-declaration se hoti hai, aap haath mein aane waali income declare kar sakte hain."

---

### Persona 9: The e-Shram/PMMVY Intersection Edge Case

**Raw user input (as they would actually type/say, in Hinglish):**
> "Meri bahu pregnant hai. Hamari income zyaada hai lekin hum log construction mein kaam karte hain, thekedari. E-shram card bana tha mere aur uska bhi. Bahu ko matritva waali scheme chahiye. Lekin humne suna hai income 8 lakh se zyaada ho toh nahi milti. Hamare ghar ka total 10-11 lakh ho jaata hai, lekin sirf hamare pati ka 7 lakh hai. Kaun ki income count hogi?"

**Parsed profile (what the system would try to extract):**
- Name: Not stated (speaking on behalf of bahu)
- Age: Bahu — unknown (pregnant, adult female)
- Gender: Female (bahu is the applicant)
- Location (state/district/urban-rural): Not stated
- Occupation: Bahu — likely construction/informal worker (e-Shram card); speaker — contractor
- Monthly/Annual income: Household ₹10-11L total; Bahu's husband's income ₹7L; unclear what "bahu's income" is
- Family composition: Joint family; bahu (applicant), husband (₹7L income), in-laws (additional income)
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: e-Shram card (bahu confirmed)
- Bank account: Not stated
- Existing schemes: None mentioned for bahu
- Other relevant info: e-Shram card is a qualifying criterion for PMMVY regardless of income

**Why this persona is adversarial:**
- PMMVY's income criterion is "net family income < ₹8L" — but "family" is not defined. If family = nuclear unit (bahu + husband), income = ₹7L → eligible. If family = joint household, ₹10-11L → ineligible.
- But this entire income debate is **irrelevant** — the bahu has an e-Shram card, which is an **independent qualifying criterion** for PMMVY. She qualifies on that alone, regardless of income.
- A system that only checks income and ignores the disjunctive OR criteria in PMMVY would produce a wrong rejection.
- This tests whether the engine correctly implements the OR logic in PMMVY: `income < 8L OR e-Shram card OR MGNREGA card OR BPL card OR ...`

**Expected system behavior:**
- PMMVY: ELIGIBLE — e-Shram card is a direct qualifying criterion. Income question is **irrelevant** once this criterion is met.
- System should say: "e-Shram card hone se bahu PMMVY ke liye eligible hain, income threshold check karne ki zarurat nahi."
- Do NOT get drawn into the joint vs nuclear family income debate for this scheme.
- However, still ask for age confirmation (must be 18+) and government employment status (disqualifier).
- Surface PMJDY if bank account unknown — needed for DBT benefit delivery.

---

### Persona 10: The Pension-Drawing Senior Asking for More Benefits

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main 72 saal ka hoon. Retirement ke baad se ghar par hoon. Ek choti si pension aati hai, private company waali, 4500 mahina. Koi sarkari scheme nahi mili kabhi. Ab suna hai ki 70 saal ke baad Ayushman Bharat milta hai sabko. Kya main qualify karta hoon? Aur koi aur scheme bhi ho toh batao. Aadhar aur bank account dono hain."

**Parsed profile (what the system would try to extract):**
- Name: Not stated
- Age: 72
- Gender: Male (implied)
- Location (state/district/urban-rural): Not stated
- Occupation: Retired (private sector)
- Monthly/Annual income: ₹4,500/month pension = ₹54,000/year
- Family composition: Not stated
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: Aadhaar, bank account
- Bank account: Yes (confirmed)
- Existing schemes: Private pension (not EPFO/NPS — described as "private company waali")
- Other relevant info: Age 72 — within PMJAY's 2024 70+ universal expansion; income ₹54,000/year is below APY disqualifier but APY age cap is 40

**Why this persona is adversarial:**
- PMJAY 70+ expansion (2024): "all citizens aged 70+ regardless of income" — he qualifies. But the system must check whether "private company pension" was from a CGHS-eligible employer (government or PSU). If yes, he may be directed to CGHS instead of PMJAY. The question is whether he has **existing government health insurance** — which he hasn't mentioned but must be asked.
- APY: He is 72 — far outside the 18-40 enrollment window. Hard INELIGIBLE. But his private pension at ₹4,500/month is less than the APY minimum benefit (₹1,000-5,000) — an irony the system should not explain unless asked.
- IGNOAPS (old age pension): ₹54,000/year income may disqualify him from BPL-based IGNOAPS. The BPL threshold varies by state but ₹54,000/year likely crosses it.
- PMSBY/PMJJBY: Age 72 — PMSBY covers up to 70 (INELIGIBLE by one year). PMJJBY covers up to 50 for new enrollment. Both hard INELIGIBLE.
- A system without the 2024 PMJAY 70+ amendment would wrongly reject him from his most important entitlement.

**Expected system behavior:**
- PMJAY: ELIGIBLE (high confidence) — age 72 triggers the 2024 universal 70+ rule. Ask: "Kya aap kisi sarkari naukri mein the jahan CGHS ya ESIC milta tha?" If yes, flag possible CGHS overlap. If no, ELIGIBLE.
- APY: INELIGIBLE — age 72 exceeds maximum enrollment age of 40. Hard reject.
- PMSBY: INELIGIBLE — age 72 exceeds coverage ceiling of 70. Hard reject.
- PMJJBY: INELIGIBLE — age 72 far exceeds enrollment window. Hard reject.
- IGNOAPS: AMBIGUOUS — income ₹54,000/year may be above BPL threshold but depends on state. Ask location. Note: "Aapki pension ₹54,000/year hai — yeh state ke BPL threshold se zyaada ho sakta hai. State specific hai."
- PMJDY: Likely already has an account — ask; if yes, skip.
- Surface PMJAY prominently — it is the highest-value scheme and he is unambiguously eligible.

---

## Summary: What These 10 Personas Test

| # | Persona | Primary Ambiguity Stressed |
|---|---|---|
| 1 | Crop-failed landowner | Prior-year IT filing vs current-year zero income |
| 2 | Cash-rich vegetable seller | BPL card ≠ SECC enrollment; no income proof ≠ ineligible |
| 3 | Joint family income trap | Nuclear vs joint household income for PMAY |
| 4 | Seasonal sugarcane cutter | Annual vs seasonal income; migrant domicile ambiguity |
| 5 | GST-registered tailor | GST registration ≠ income tax filing; BPL + GST coexistence |
| 6 | Widow on existing pension | Stacking allowed; SECC D3 category; multiple scheme eligibility |
| 7 | Income threshold crosser | Recent income change; revenue vs profit; trade-specificity |
| 8 | Revenue-profit confuser | Turnover vs net profit; income definition varies by scheme |
| 9 | e-Shram/PMMVY intersection | OR logic in eligibility criteria; e-Shram overrides income gate |
| 10 | Pension-drawing senior | 2024 PMJAY 70+ amendment; age-gated disqualifications |

## Engine Failure Modes These Would Trigger (If Not Handled)

1. **Conflating zero current income with IT-non-filer** (Persona 1) — incorrect eligibility grant
2. **BPL card → PMJAY eligibility** shortcut (Persona 2) — false positive
3. **Household vs nuclear income** not disambiguated (Persona 3) — wrong PMAY result
4. **Monthly income prompt to seasonal worker** (Persona 4) — garbage-in on income field
5. **GST number → income_tax_payer = True** (Persona 5) — wrongly bars APY/PM-KISAN
6. **Existing scheme → blocks all other schemes** (Persona 6) — false negatives across the board
7. **Not asking scheme name for prior rejection** (Persona 7) — context-free evaluation
8. **Not clarifying revenue vs profit** before income-gated schemes (Persona 8) — wrong slab assignment
9. **Checking income gate when OR criterion already met** (Persona 9) — unnecessary ambiguity, possible wrong rejection
10. **Missing 2024 PMJAY 70+ amendment** (Persona 10) — catastrophic miss on highest-value scheme
