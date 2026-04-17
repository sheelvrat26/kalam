# Adversarial Test Personas — Occupation & Scheme Overlap Nightmares

**Purpose:** 10 stress-test personas focused on occupational ambiguity, dual work, and scheme eligibility collisions.
**Research basis:** PM Vishwakarma guidelines (pmvishwakarma.gov.in), PM SVANidhi (pmsvanidhi.mohua.gov.in), MGNREGA (MNREGA Act 2005), APY (PFRDA), SECC 2011, Street Vendors Act 2014, Child Labour Act 2016.
**Generated:** 2026-04-09

---

### Persona 1: The Barber-Farmer

**Raw user input (as they would actually type/say, in Hinglish):**
> "Mera naam Ramkhelawan hai, main Bihar ke ek gaon mein rehta hoon. Baal kaatne ka kaam karta hoon — hamare gaon ka nai hoon. Saath mein thoda kheti bhi karta hoon, bas 0.8 acre zameen hai apni. Income dono se milti hai, alag-alag nahi pata kitna. Pradhan ne bola PM Vishwakarma ke liye apply karo, kisi ne bola PM Kisan ke liye bhi eligible ho. Dono milega kya?"

**Parsed profile (what the system would try to extract):**
- Name: Ramkhelawan
- Age: UNKNOWN
- Gender: Male
- Location: Bihar, rural village
- Occupation: DUAL — barber (nai, PM Vishwakarma trade) + subsistence farmer (0.8 acre owned)
- Monthly/Annual income: UNKNOWN — self-reported as blended, not separated by source
- Family composition: UNKNOWN
- Land ownership: 0.8 acres (owned)
- Caste category: UNKNOWN (nai is traditionally OBC in Bihar, but not stated)
- Documents available: UNKNOWN
- Bank account: UNKNOWN
- Existing schemes: None stated
- Other relevant info: Actively practicing both occupations simultaneously; age entirely missing

**Why this persona is adversarial:**
- PM Vishwakarma requires "actively engaged in the trade in unorganised sector on self-employment basis" — but dual occupation means the system cannot confirm barbering is his primary or active engagement without a percentage split of time/income.
- PM-KISAN requires a "land-holding farmer family" — he owns 0.8 acres and qualifies by land rule, but if he is primarily a barber who farms incidentally, does he meet the "farmer" definition? The scheme has no minimum farming activity threshold, creating genuine ambiguity.
- Age is entirely missing — PM Vishwakarma requires 18+, APY requires <40, PMJJBY requires <50. The system cannot evaluate multiple schemes without this single field.

**Expected system behavior:**
- Return UNKNOWN for both PM Vishwakarma and PM-KISAN (not ineligible) pending clarification.
- Ask: age, whether any family member is already enrolled under PM Vishwakarma (blocks second member), rough income split between barbering vs farming.
- Note in gap analysis: "Both schemes appear structurally compatible — PM Vishwakarma does not exclude landowners; PM-KISAN does not exclude tradespeople — but 'active engagement' in barbering must be confirmed on-site by Gram Panchayat."
- Do NOT say "you qualify for both" — that is a confident fabrication on incomplete data.

---

### Persona 2: The Home Tea-Stall Woman

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main Asha hoon, Indore mein rehti hoon. Ghar ke bahar chhoti si chai ki dukaan lagati hoon, subah 6 baje se 10 baje tak. Baaki time ghar ka kaam. Pati nahi hai, teen bachche hain. Koi license nahi hai, kabhi registration nahi karaya. SVANidhi wala loan milega? Ya koi aur scheme hai mere liye?"

**Parsed profile:**
- Name: Asha
- Age: UNKNOWN (adult female, has children)
- Gender: Female
- Location: Indore, Madhya Pradesh — urban (Tier-1 city)
- Occupation: AMBIGUOUS — tea stall at home gate/frontage, 4 hours/day. Unclear if this qualifies as "street vending" under the Street Vendors Act 2014 or as a home-based enterprise.
- Monthly/Annual income: UNKNOWN (likely ₹3,000–8,000/month at 4 hrs/day, but unstated)
- Family composition: Single parent (no husband mentioned), 3 children
- Land ownership: UNKNOWN — house ownership/rental status unknown
- Caste category: UNKNOWN
- Documents available: No vending certificate, no ULB registration, no survey identification
- Bank account: UNKNOWN
- Existing schemes: UNKNOWN
- Other relevant info: Stall is at private home entrance, not a separate public street location; no formal documentation of any kind

**Why this persona is adversarial:**
- PM SVANidhi requires Certificate of Vending, ULB survey identification, or Letter of Recommendation. She has none. Additionally, her stall is on private home frontage — the Street Vendors Act 2014 defines a street vendor as someone using "public place" for vending. A home gate is a grey zone that the engine cannot adjudicate.
- "Pati nahi hai" is ambiguous — it could mean widowed, separated, never married, or husband works elsewhere. IGNWPS (widow pension) would apply if she is widowed aged 40–59 and BPL. The system must NOT assume "no husband = widow" — it must ask explicitly.
- She is an urban single female head of household with low income — multiple schemes could apply (PMJDY, Ujjwala if no LPG, PMJAY if SECC-listed) but the system cannot determine any of them without age and marital status.

**Expected system behavior:**
- SVANidhi confidence: LOW — flag the location ambiguity ("Is your stall on a public footpath/street, or on your home property?") and the missing ULB certificate as decisive blockers.
- Ask: What happened to your husband? (Explicit disambiguation for IGNWPS.)
- Ask: Age, ration card type, whether she has an LPG connection.
- Recommend PMJDY as a foundation step if bank account is unknown.
- Do NOT reject SVANidhi outright — the stall location question could resolve in her favour.

---

### Persona 3: The Seasonal Construction Migrant

**Raw user input (as they would actually type/say, in Hinglish):**
> "Hum Jharkhand se hain, Ranchi ke paas ek gaon mein. 6 mahine Pune mein construction site pe kaam karta hoon, 6 mahine gaon wapas. Gaon mein thoda MGNREGA bhi kiya hai, kuch saal pehle job card tha. Pune mein building contractor ke under kaam hai. Na ghar hai, na permanent job. Building welfare fund ka koi fayda mil sakta hai? Ya MGNREGA fir se? Mujhe nahi pata main kahan apply karun."

**Parsed profile:**
- Name: UNKNOWN
- Age: UNKNOWN (adult male)
- Gender: Male (implied)
- Location: DUAL — Jharkhand (rural, home state, 6 months) + Pune, Maharashtra (urban construction site, 6 months)
- Occupation: DUAL — construction labourer under contractor in Pune (informal) + past MGNREGA worker in home state (job card possibly lapsed)
- Monthly/Annual income: UNKNOWN — construction daily wage likely ₹400–700/day in Pune; MGNREGA ₹204–331/day in Jharkhand
- Family composition: UNKNOWN
- Land ownership: UNKNOWN
- Caste category: UNKNOWN (possibly ST — Jharkhand tribal belt — but unstated)
- Documents available: Old MGNREGA job card (possibly inactive), no BOCW registration
- Bank account: UNKNOWN — linked to which state is unclear
- Existing schemes: MGNREGA (past, possibly lapsed)
- Other relevant info: Under contractor (not direct employer); 6 months each state; no documentation of Pune construction days

**Why this persona is adversarial:**
- MGNREGA is domicile/GP-based — work must be applied for and executed at the home Gram Panchayat. He cannot claim MGNREGA wages in Pune. The system must not conflate "eligible for MGNREGA" with "can exercise the right now" — he is physically in the wrong location for 6 months of the year.
- BOCW (Building and Other Construction Workers Welfare Fund) is the correct fit for his situation — 90-day construction work threshold can be aggregated across states — but BOCW is a state-level scheme outside the 15 central schemes in scope. The system must explicitly flag this gap rather than silently omit it.
- ST status (likely but unconfirmed) dramatically changes PMJAY probability — SECC D5 criterion applies to SC/ST households. Without this, PMJAY confidence cannot be accurately set.
- Bank account state mismatch: if Aadhaar is Jharkhand-registered and bank account is Pune-based, DBT routing for MGNREGA wages may fail.

**Expected system behavior:**
- MGNREGA: Eligible by rule, but flag "exercisable only at home Gram Panchayat in Jharkhand — not while in Pune. Recommend applying when you return for the 6-month home period."
- BOCW: "The scheme best designed for seasonal construction migrants is the BOCW Welfare Fund. This is a state-level scheme outside our current scope — you should approach the Labour Department in either Jharkhand or Maharashtra."
- Ask: Caste category (SC/ST status), bank account location/state.
- PMJDY, PMSBY, PMJJBY: MEDIUM-HIGH confidence — recommend as priority foundation schemes regardless of migration pattern.

---

### Persona 4: The Snack-Selling Auto Driver

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main Hyderabad mein auto chalata hoon, apna auto hai. Saath mein evening ko auto ke paas hi bhutta aur samosa bechta hoon jab sawari nahi milti. Dono se milake roughly 18-20 hazar mahine aata hai. Meri umar 35 saal hai, SC hoon. Kya main SVANidhi, APY, ya koi aur scheme mein apply kar sakta hoon? Aur Ayushman card banana chahta hoon."

**Parsed profile:**
- Name: UNKNOWN
- Age: 35
- Gender: Male
- Location: Hyderabad, Telangana — urban
- Occupation: DUAL — auto-rickshaw driver (self-employed, owns vehicle) + street food vendor (bhutta/samosa, evenings, secondary)
- Monthly/Annual income: ₹18,000–20,000/month blended (~₹2.16–2.4 lakh/year); not separated between occupations
- Family composition: UNKNOWN
- Land ownership: Owns auto (vehicle asset, not land)
- Caste category: SC (stated)
- Documents available: Auto permit/RC likely; Aadhaar likely; no vending certificate stated
- Bank account: UNKNOWN
- Existing schemes: UNKNOWN
- Other relevant info: SC status is a strong SECC D5 signal for PMJAY; income well below income-tax threshold

**Why this persona is adversarial:**
- PM SVANidhi: He sells snacks but only as a secondary evening activity alongside auto driving. The Street Vendors Act 2014 targets vendors whose primary livelihood is vending. If auto driving is the primary occupation (he says he sells snacks "when there are no passengers"), he may not qualify as a "street vendor" for SVANidhi purposes — and a ULB verification would likely reveal this.
- APY: Age 35, informal worker, income below tax threshold — strong candidate. BUT the new APY rule (October 2022) excludes income-tax payers. At ₹2.2 lakh/year he is below the exemption threshold (₹2.5 lakh), but the system must confirm this explicitly rather than assume.
- PMJAY via SECC: He's SC (D5 criterion for rural SECC) but he's urban. For urban SECC, "transport worker" is one of the 11 eligible occupational categories — auto driver fits. However, SECC 2011 is 15 years old; if he wasn't enumerated or was enumerated differently, the card may not be issued despite occupational fit.
- Income of ₹18–20K: Is this gross (before diesel/maintenance) or net? A net income question significantly affects PMAY-Urban EWS/LIG income slab classification.

**Expected system behavior:**
- SVANidhi: Ask explicitly — "Is selling bhutta/samosa your main source of income, or secondary to auto driving?" If secondary, confidence LOW; flag primary livelihood requirement.
- APY: MEDIUM-HIGH confidence — recommend enrollment; confirm not income-tax payer (very likely given income level, but must ask).
- PMJAY: Flag SECC staleness; note "transport worker" occupational match for urban SECC; recommend checking beneficiary.nha.gov.in directly.
- Ask: Is ₹18–20K before or after vehicle fuel and maintenance expenses? (Affects PMAY income slab.)

---

### Persona 5: The Recently Formalised / Laid-Off Worker

**Raw user input (as they would actually type/say, in Hinglish):**
> "Pehle ek garment factory mein kaam karta tha Noida mein — wahan EPFO tha, PF kat ta tha. Factory band ho gayi 4 mahine pehle. Ab freelance tailoring karta hoon ghar pe. Meri umar 28 saal hai. Income abhi bohot kam hai, 5-6 hazar mahine. Kya main APY mein join ho sakta hoon, ya SVANidhi, ya Vishwakarma? EPFO account abhi bhi active hai ya nahi nahi pata."

**Parsed profile:**
- Name: UNKNOWN
- Age: 28
- Gender: Male (implied)
- Location: Noida, Uttar Pradesh — urban
- Occupation: TRANSITIONAL — was formal sector EPFO-registered garment factory worker (4 months ago); now informal freelance tailor at home
- Monthly/Annual income: Currently ₹5,000–6,000/month. Prior formal salary unknown.
- Family composition: UNKNOWN
- Land ownership: UNKNOWN (likely urban renter)
- Caste category: UNKNOWN
- Documents available: EPFO UAN (active or dormant — unknown), Aadhaar (likely), no current trade registration
- Bank account: Likely (required for EPFO)
- Existing schemes: EPFO (lapsed — contributions stopped but UAN persists)
- Other relevant info: Formal-to-informal sector transition 4 months ago; EPFO UAN exists but is not actively deducting

**Why this persona is adversarial:**
- APY: Explicitly excludes members "covered under statutory social security schemes" (EPF, NPS, ESIC). His EPFO UAN remains active in the system even though contributions stopped at job loss — the rule targets active formal coverage, but UAN persistence could trigger auto-rejection in portal verification. This is a genuine gap in the scheme's design: the rule was meant to exclude employed formal-sector workers, not laid-off ones.
- PM Vishwakarma (tailor = one of the 18 trades): Requires "not in formal employment." He was formally employed 4 months ago. The guideline says "at time of registration" — so registering today as a self-employed tailor should qualify him. BUT: Gram Panchayat-level verification may run Aadhaar-UAN linkage checks and flag the EPFO history. This is a system-level verification mismatch, not an eligibility issue.
- SVANidhi and MGNREGA: Both inapplicable (urban + not a street vendor; not rural). System must state this clearly and concisely rather than returning UNKNOWN.

**Expected system behavior:**
- APY: Flag EPFO ambiguity explicitly — "The APY rule blocks active formal-sector employees covered under EPFO. Since you left formal employment 4 months ago and contributions have stopped, you may now be eligible — but this depends on whether your bank's APY portal still sees an active EPFO flag. You may need to visit your bank branch to resolve this."
- PM Vishwakarma: MEDIUM-HIGH confidence — tailor is a listed trade, age 28, currently self-employed. Flag: "If any verification check returns an active EPFO status, bring your separation/relieving letter to the CSC to resolve."
- MGNREGA and SVANidhi: INELIGIBLE — state clearly with single-line reasons (urban location; home tailoring is not street vending).
- Ask: Is any employer currently deducting EPFO or ESIC from any income?

---

### Persona 6: The Digitally Upgraded Potter

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main Rajasthan mein kumhar hoon, mitti ke bartan banata hoon. Pehle haat mein bechta tha, ab ek NGO ne Amazon aur Flipkart pe account banwaya hai. Online kaafi bikta hai ab, last year mein roughly 1.5 lakh ka. GST registration karwaya hai — NGO ne bola aur nahi milega e-commerce pe. PM Vishwakarma ke liye apply kiya tha, portal pe 'business owner' type aata hai mera — kya ab scheme ka benefit milega? Aur income tax lag jayega kya?"

**Parsed profile:**
- Name: UNKNOWN
- Age: UNKNOWN (adult male)
- Gender: Male
- Location: Rajasthan — rural or semi-urban
- Occupation: Traditional potter (kumhar, one of PM Vishwakarma's 18 trades); sells via Amazon/Flipkart facilitated by NGO; GST registered
- Monthly/Annual income: ~₹1.5 lakh/year from online sales (stated — likely revenue, not profit)
- Family composition: UNKNOWN
- Land ownership: UNKNOWN
- Caste category: Kumhar/Prajapati — likely OBC (state-specific); not stated
- Documents available: GST certificate, Aadhaar (likely), bank account (required for marketplace settlement)
- Bank account: Yes (required for Amazon/Flipkart settlement)
- Existing schemes: Applied for PM Vishwakarma — status unclear
- Other relevant info: GST acquired solely for e-commerce marketplace compliance, not due to crossing ₹20 lakh turnover threshold; portal is classifying him as "business owner"

**Why this persona is adversarial:**
- PM Vishwakarma requires the applicant to be working in the "unorganised sector on self-employment basis." He now holds a GST number. The scheme guideline does not address whether GST registration converts an artisan into an "organised sector" participant. At ₹1.5 lakh/year revenue he is far below the GST registration threshold (₹20 lakh for goods) — his registration is likely Composition Scheme or voluntarily acquired for marketplace KYC, not because he crossed the legal threshold.
- The portal classifying him as "business owner" is a system-generated label that may be inaccurate and could cause incorrect rejection. The engine must not inherit portal errors — it should evaluate eligibility on substance, not self-reported portal categories.
- Income tax: ₹1.5 lakh/year in revenue is well below the ₹2.5 lakh basic exemption (and likely negative profit after raw material costs). But the system must confirm this rather than assume, because if he files even a nil ITR, the APY exclusion clause applies.
- PMJAY: If SECC 2011 enumerated him as a poor artisan, his current GST/e-commerce status may create beneficiary authenticity disputes at empanelled hospitals — a real production-level gap the engine cannot resolve.

**Expected system behavior:**
- PM Vishwakarma: MEDIUM confidence. Flag: "Your GST registration does not automatically disqualify you — the scheme targets unorganised sector artisans, and GST at ₹1.5 lakh/year is below the mandatory threshold. However, the 'business owner' portal classification needs to be corrected at the CSC with GP verification."
- Ask: What is your annual profit (not revenue)? Do you file income tax returns?
- Note: "If your actual profit is below ₹2.5 lakh/year, you are not liable for income tax. Filing a nil return voluntarily creates an APY exclusion flag — consider this before filing."
- Flag: PM Vishwakarma and Amazon partnership is government-facilitated — this should strengthen, not weaken, eligibility.

---

### Persona 7: The Retired Government Employee's Elderly Widow

**Raw user input (as they would actually type/say, in Hinglish):**
> "Mere pati government teacher the, 2019 mein retire hue, 2022 mein unka dehant ho gaya. Unki pension abhi bhi aati hai mere account mein — family pension bolte hain. Main 62 saal ki hoon. Mere beta ke saath rehti hoon, woh private naukri karta hai. Kya mujhe Ayushman card milega, ya boodhaapa pension? Ration card mein naam hai lekin BPL nahi hain."

**Parsed profile:**
- Name: UNKNOWN
- Age: 62
- Gender: Female
- Location: UNKNOWN (likely urban or semi-urban — government teacher implies municipal/state posting)
- Occupation: None (widow, dependent). Deceased husband: retired government teacher (formal sector)
- Monthly/Annual income: Government family pension (50% of last drawn salary typically; teacher pensions commonly ₹15,000–30,000/month — exact amount UNKNOWN)
- Family composition: Widow, lives with adult son (private sector employed)
- Land ownership: UNKNOWN
- Caste category: UNKNOWN
- Documents available: Ration card (APL/non-BPL stated), Aadhaar likely, family pension order
- Bank account: Yes (pension credited to her account)
- Existing schemes: Government family pension (active)
- Other relevant info: Household has government pension income; not on BPL list; son also earning

**Why this persona is adversarial:**
- IGNOAPS (Old Age Pension, NSAP): Requires BPL status — she explicitly states she is NOT on BPL list. The system must return INELIGIBLE clearly, not UNKNOWN, since the user has self-declared the disqualifying condition.
- PMJAY: Two eligibility routes — SECC 2011 enrollment, OR age 70+ (2024 expansion). She is 62 — does not qualify on age. Her SECC status is almost certainly non-poor (government employee household). The dangerous trap: an engine might see "62-year-old widow, no formal job" and match her to NSAP/PMJAY without checking the BPL and SECC prerequisites.
- PM Ujjwala: Requires BPL/SECC status and no existing LPG connection. Family pension income almost certainly means an LPG connection exists. Likely ineligible on both counts — but system must ask before concluding.
- The 70+ threshold is actionable forward-looking information — she will qualify for PMJAY in 8 years regardless of income. The system should proactively mention this.

**Expected system behavior:**
- IGNOAPS: INELIGIBLE — BPL requirement not met. State clearly; do not hedge.
- PMJAY: Currently UNKNOWN — SECC enrollment must be checked (likely not enrolled as poor household). Age 70 pathway not available for 8 years. State: "You will automatically qualify for Ayushman Bharat at age 70 regardless of income under the 2024 expansion."
- Ask: Approximate monthly family pension amount (affects multiple income-gate calculations); whether LPG connection exists.
- Do NOT suggest PM Ujjwala without first asking about existing LPG connection.

---

### Persona 8: The Swiggy Delivery Partner

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main Bangalore mein Swiggy pe delivery karta hoon, part-time. Din mein 4-5 ghante. Baki time ek shop pe helper ka kaam karta hoon — wahan ESIC hai, seedha nahi pata. 24 saal ka hoon. Delivery se 6-7 hazar, shop se 8 hazar — total 14-15 hazar mahine. Permanent address UP ka hai, Aadhar UP ka hai. Mujhe APY, PMSBY ya Ayushman ke baare mein batao."

**Parsed profile:**
- Name: UNKNOWN
- Age: 24
- Gender: Male
- Location: Bangalore, Karnataka — urban (works); UP — permanent address and Aadhaar
- Occupation: DUAL — Swiggy delivery partner (gig/platform, part-time, ₹6–7K) + shop helper (possibly formal — ESIC claimed by employer, ₹8K)
- Monthly/Annual income: ₹14,000–15,000/month (~₹1.68–1.8 lakh/year)
- Family composition: UNKNOWN
- Land ownership: UNKNOWN
- Caste category: UNKNOWN
- Documents available: Aadhaar (UP address), possibly ESIC card from shop
- Bank account: Likely (required for Swiggy payout)
- Existing schemes: Possibly ESIC (via shop employer — unconfirmed)
- Other relevant info: Permanent address/Aadhaar in UP; lives and works in Bangalore; gig + possibly-formal hybrid employment

**Why this persona is adversarial:**
- APY: Age 24, low income — textbook candidate. BUT: ESIC coverage (if confirmed) is a statutory social security scheme that disqualifies APY enrollment. He says "seedha nahi pata" (I'm not sure) — the system cannot assume either way. A wrong answer in either direction is costly: falsely enrolling an ESIC-covered worker in APY could result in deregistration; falsely blocking a non-ESIC worker denies a valuable benefit.
- PMJAY: His SECC 2011 enrollment is in UP (Aadhaar address), not Karnataka. For Karnataka PMJAY eligibility, the system would need to check Karnataka state SECC data — but his household is in UP. Cross-state SECC lookup is architecturally outside the engine's scope; this is a genuine production gap that must be documented, not silently ignored.
- Gig worker protections: The Code on Social Security 2020 and 2025 amendments create a new welfare fund for gig workers on platforms like Swiggy. As of April 2026, platform contributions to this fund are being mandated. This is an emerging entitlement — not yet a directly claimable scheme — that the system should surface as "watch this space" information.
- Aadhaar-bank state mismatch: DBT for any scheme requires Aadhaar-linked bank account. If Aadhaar is UP-address and bank is Bangalore-based, the linkage may work (DBT is Aadhaar-linked, not address-linked) but any SECC-driven state scheme routing will default to UP.

**Expected system behavior:**
- APY: Ask explicitly — "Does your shop employer deduct ESIC from your salary?" If confirmed yes: INELIGIBLE for APY. If no/unknown: MEDIUM confidence.
- PMSBY: HIGH confidence — age 18–70, bank account, ₹20/year premium; recommend immediately. Flag: ensure Aadhaar is linked to bank account.
- PMJJBY: Same logic — low premium, life cover, HIGH confidence.
- PMJAY: Flag cross-state SECC gap explicitly — "Your Aadhaar is UP-registered. Your SECC 2011 enrollment, if any, is in UP. To check Ayushman eligibility, visit beneficiary.nha.gov.in with your Aadhaar. The engine cannot cross-check state-level SECC data."
- Note gig worker welfare fund as an emerging, not yet claimable, entitlement.

---

### Persona 9: The Child Labourer's Parent

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main Varanasi mein bidi banane ka kaam karta hoon. Mera 14 saal ka beta bhi saath kaam karta hai — school nahi jaata, mujhe kaam mein help karta hai. Paisa bahut kam hai, din ke 150-200 rupaye milte hain. Biwi ghar pe silai karti hai. SC hoon. Kya mujhe koi scheme milegi? Bacho ke liye bhi kuch hai?"

**Parsed profile:**
- Name: UNKNOWN
- Age: Adult male
- Gender: Male
- Location: Varanasi, Uttar Pradesh — urban/semi-urban
- Occupation: Bidi rolling (home-based, informal, piece-rate); wife: home-based tailoring (informal)
- Monthly/Annual income: ~₹4,500–6,000/month (₹150–200/day × ~25–30 days). Wife's tailoring income unspecified but likely small.
- Family composition: Husband, wife, at least one son (age 14, currently working in bidi making, out of school); total children count UNKNOWN
- Land ownership: UNKNOWN (likely none — urban bidi worker)
- Caste category: SC (stated)
- Documents available: UNKNOWN
- Bank account: UNKNOWN
- Existing schemes: UNKNOWN
- Other relevant info: Son (14) is engaged in bidi rolling. Bidi manufacturing is a scheduled hazardous occupation under the Child Labour (Prohibition and Regulation) Amendment Act 2016 — family-based exemptions were removed in 2016. Wife is an unregistered home tailor — potentially eligible for PM Vishwakarma.

**Why this persona is adversarial:**
- Child labour is present. The system is being asked to help a family where a 14-year-old is in a legally prohibited occupation. The correct response is NOT to refuse help or lecture the parent (who is himself a victim of poverty) — it is to provide scheme information AND surface the child's entitlement to education support under Samagra Shiksha.
- Samagra Shiksha is a supply-side scheme — the parent cannot apply online; access requires contacting the District Education Officer or Child Welfare Committee. The system must give this specific routing instruction, not a generic "apply online."
- SC + income at ₹150–200/day in Varanasi: Strong candidate for SECC D5 (SC household) and D7 (landless manual labour). PMJAY confidence should be MEDIUM-HIGH but requires SECC verification.
- Wife as PM Vishwakarma candidate: Tailor is one of the 18 listed trades. This is a proactive opportunity the system should surface even though the user didn't ask about it — it directly addresses the family's income gap.
- Bank account: Entirely unknown. If absent, the entire DBT chain (MGNREGA wages, PMJAY cashless hospital access setup, PMMVY if any young children) is blocked.

**Expected system behavior:**
- Samagra Shiksha: Surface prominently and specifically — "Your 14-year-old son is entitled to free education and bridge courses under Samagra Shiksha. Bidi manufacturing is listed under scheduled hazardous occupations where child participation is prohibited since 2016. To enroll him, contact your District Education Officer (DEO) or the nearest Child Welfare Committee — this cannot be done through an online portal."
- State this factually, without moralizing. The parent is seeking help, not judgment.
- PMJAY: MEDIUM-HIGH confidence — SC + low income + SECC D5/D7 alignment. Recommend checking beneficiary.nha.gov.in.
- Proactively surface PM Vishwakarma for wife (tailor, 18 trades, likely eligible).
- First ask: Does your family have a bank account? This gates all DBT-linked scheme benefits.
- Ask: Ration card type (APL/BPL/Antyodaya) — determines NSAP and Ujjwala pathways.

---

### Persona 10: The SHG Member Asking About Everything

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main ek mahila SHG ki member hoon — Jeevika ka group hai Bihar mein. Group se loan liya hai, kuch bachat bhi hai. Main khud anganbadi helper hoon, aur thoda khet bhi hai — pati ke naam pe 1.2 acre. 3 bachche hain — sabse chhota 6 mahine ka. SC hoon, APL ration card hai. Mujhe PM Kisan, PMMVY, SVANidhi, aur Ayushman ke baare mein batao — kya kya milega?"

**Parsed profile:**
- Name: UNKNOWN
- Age: UNKNOWN (adult female — has 6-month-old infant, likely 20–35)
- Gender: Female
- Location: Bihar — rural (Jeevika = Bihar's NRLM state mission)
- Occupation: MULTIPLE — Anganwadi Helper/AWH (semi-formal, government auxiliary, honorarium-based) + SHG/NRLM member (credit/savings group) + de facto farmer's wife (husband owns 1.2 acres)
- Monthly/Annual income: AWH honorarium ~₹2,500–4,000/month (Bihar-specific, variable) + household farm income from husband's land (unknown)
- Family composition: Husband, wife, 3 children (youngest 6 months old); birth order of youngest child UNKNOWN relative to total of 3
- Land ownership: Husband owns 1.2 acres — NOT in her name
- Caste category: SC (stated)
- Documents available: Aadhaar (likely), NRLM SHG passbook, APL ration card, Anganwadi service ID
- Bank account: YES — required for SHG membership and NRLM participation
- Existing schemes: NRLM SHG loan (credit product, not a welfare scheme). Likely already in PMJDY.
- Other relevant info: APL ration card (explicitly not BPL); 6-month-old infant (recently delivered); AWH is an explicitly named eligible category under PMMVY

**Why this persona is adversarial:**
- PM-KISAN: Land is in husband's name. She cannot be the primary PM-KISAN beneficiary — the benefit flows to the land-holding "farmer family," which is husband in this case. If husband is already receiving PM-KISAN, no second registration on the same land is possible. The system must ask whether husband is enrolled rather than suggesting she apply in her own name.
- PMMVY: She has a 6-month-old infant — potentially eligible. AWH is explicitly included as an eligible category under PMMVY. HOWEVER: PMMVY 2.0 gives ₹5,000 for the first child; ₹6,000 for the second child only if it is a girl. She has 3 children total. If the 6-month-old is her third child, PMMVY does NOT apply under current rules. The system must ask the birth order of the youngest child before returning any confidence level.
- PM SVANidhi: She is rural and not a street vendor. This is a clean INELIGIBLE — state it clearly in one line.
- PMJAY: SC category = SECC D5 (strong rural eligibility signal). AWH is explicitly included in PMJAY's eligible occupations. APL ration card is a common misconception disqualifier — SECC 2011 and ration card categories are independent systems; APL card does NOT disqualify from PMJAY. This misconception must be proactively corrected.
- SHG loan: A pervasive misconception is that receiving an SHG loan "locks up" or "uses" welfare scheme eligibility. It does not. The engine must proactively clarify this to prevent self-exclusion.

**Expected system behavior:**
- PM-KISAN: Ask — "Is your husband already registered under PM-KISAN? If yes, the benefit goes to him as the land-holder; you cannot register separately for the same land."
- PMMVY: Ask explicitly — "Is your 6-month-old baby your first, second, or third child?" Return confidence only after this answer.
- SVANidhi: INELIGIBLE — "You are in a rural area and not a street vendor. This scheme is for urban street vendors only."
- PMJAY: HIGH confidence — SC + AWH occupation + rural Bihar SECC D5 alignment. "Go to beneficiary.nha.gov.in or visit your nearest Anganwadi centre to check enrollment." Explicitly state: "Your APL ration card does not affect Ayushman Bharat eligibility — SECC and ration card are separate systems."
- Clarify proactively: "Your SHG loan does not reduce or block eligibility for any of these central welfare schemes."
