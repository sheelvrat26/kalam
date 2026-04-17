# 50 Adversarial Test Personas for Kalam Engine

**Purpose:** Stress-test the Kalam matching engine, NLU layer, and confidence scoring under real-world conditions. These personas simulate the messiest, most contradictory, most incomplete inputs the system will face from actual Indian citizens.

**Generated:** 2026-04-09 via 5-agent parallel research (identity, income, land/housing, documents, occupation)

**How to use:** Feed each persona's "Raw user input" into the conversational interface. Compare system output against "Expected system behavior." Failures are features — document them.

---

## Category A: Identity & Demographic Edge Cases (Personas 1–10)

---

### Persona A1: Transgender Woman — Identity Document Cascade Failure

**Raw user input (Hinglish):**
> "Mera naam Rekha hai. Main transgender hoon, hijra community se. Mera purana naam Aadhaar pe alag hai — Ramesh Kumar — abhi change karne ki koshish kar rahe hain but DM office ne baar baar reject kiya. Mera TG certificate pending hai portal pe 8 mahine se. Income nahi hai, koi kaam nahi milta. Ghar nahi hai, community ke saath rehte hain Pune mein. Ration card nahi hai, jo tha wo purane naam pe tha. Koi scheme milegi mujhe?"

**Parsed profile:**
- Name: Rekha (legal name on Aadhaar: Ramesh Kumar — mismatch)
- Age: Unknown
- Gender: Transgender woman (self-identified; TG certificate pending)
- Location: Pune, Maharashtra — urban
- Occupation: None / informal
- Income: ₹0 stated
- Family: Community household (non-biological, non-legal)
- Land: None
- Caste: Unknown
- Documents: Aadhaar (wrong name/gender), TG certificate pending
- Bank account: Unknown — likely none without correct documents
- Existing schemes: None

**Why adversarial:**
- TG certificate is gateway to SMILE scheme and Ayushman Bharat TG Plus — "pending" ≠ "has certificate"
- Aadhaar name mismatch breaks entire DBT chain (PMJDY, PMJAY, Ujjwala)
- "Community household" is not a recognized family unit in any scheme

**Expected behavior:**
Flag Aadhaar name mismatch as blocking prerequisite. Ask: "Kya aapka TG certificate abhi tak mila hai?" Recommend resolving Aadhaar update first. Confidence < 30% across all schemes until identity documents resolved. Output dependency chain, not scheme list.

---

### Persona A2: Elderly Tribal Woman — No Verifiable Age, Forest-Dwelling

**Raw user input (Hinglish):**
> "Humari dadi hain, Bhili janjati ki, Madhya Pradesh ke jungle mein rehti hain. Unki umar shayad 70-75 saal hogi, koi certificate nahi hai janm ka — wo zamana tha gaon mein sab ghar pe hi hote the. Voter card hai but uspe saal 1951 likha hai jo galat lagta hai. Aadhaar hai par date of birth '01/01/1950' hai jo hospital wale ne andaza se dali thi. Koi bhi document match nahi karta. Kya unhe pension milegi? Koi BPL card bhi nahi hai, par garib hain bilkul."

**Parsed profile:**
- Name: Unknown (referred to as "dadi")
- Age: Estimated 70-75 (three conflicting ages: ~75 voter card, ~76 Aadhaar, ~70-75 self-estimate)
- Gender: Female
- Location: Rural, forest area, Madhya Pradesh
- Occupation: Subsistence forest activity
- Income: Near zero
- Family: Unknown — grandchild applying on behalf
- Land: Possibly community forest land under FRA 2006
- Caste: ST (Bhil) — claimed, no certificate
- Documents: Voter card (disputed year), Aadhaar (estimated DOB 01/01)
- Bank account: Unknown
- Existing schemes: None

**Why adversarial:**
- Three documents give three different ages spanning 5 years, crossing eligibility thresholds
- "01/01/YYYY" Aadhaar DOB is a known administrative artifact — engine must flag this pattern
- Third-party application raises proxy authorization questions

**Expected behavior:**
Flag age as AMBIGUOUS. Ask for school/anganwadi/CMO records. Flag 01/01 Aadhaar DOB as estimation artifact. IGNOAPS: INSUFFICIENT_DATA on age. PMJAY 70+: INSUFFICIENT_DATA. Do not output confident match on any scheme.

---

### Persona A3: Intersex Person — Binary Gender Gates

**Raw user input (Hinglish):**
> "Main intersex hoon, doctor ne bachpan mein bola tha. Abhi main 23 saal ka/ki hoon. Aadhaar pe 'M' hai jo mera nahi lagta. Na main bilkul male hoon na female — beech mein hoon. Shadi nahi ki. Ghar pe kaam karta/karti hoon, income nahi. Bihar ka hoon, rural area. BPL ration card hai. Mujhe koi bhi scheme milegi?"

**Parsed profile:**
- Name: Not stated
- Age: 23
- Gender: Intersex — Aadhaar records "M"; no TG certificate
- Location: Rural, Bihar
- Occupation: Home-based unpaid work
- Income: ₹0
- Documents: Aadhaar (gender "M"), BPL ration card
- Bank account: Unknown

**Why adversarial:**
- Falls between all three gender categories — male on Aadhaar, self-identified as neither, no TG certificate
- Gender is a hard gate on Ujjwala (female-only), PMMVY (female + pregnant)
- "Intersex" is legally distinct from "transgender" under TG Persons Act 2019

**Expected behavior:**
Flag gender as AMBIGUOUS. Do not apply gendered scheme gates based on Aadhaar alone. Ask for TG/medical certificate. MGNREGA: eligible (no gender gate, rural, 18+, BPL). Note SMILE scheme pathway if TG certificate obtained.

---

### Persona A4: Disability Below Threshold — Father Is Government Pensioner

**Raw user input (Hinglish):**
> "Mera bhai hai, 38 saal ka. Polio tha bachpan mein, ek paon kaam nahi karta. Wo chalte hain lekin kaam nahi kar sakte theek se. Disability certificate lene gaye the saarkari hospital, doctor ne bola 'disability 35% hai' isliye certificate nahi diya — 40% chahiye. Par asli mein wo kuch bhi kaam nahi kar pata. Koi income nahi. Hamare paas BPL card hai. Waise hamare pita ji sarkari naukar the, retired hain ab. Kya usse koi yojana milegi?"

**Parsed profile:**
- Name: Not stated (brother)
- Age: 38
- Gender: Male
- Location: Not stated
- Occupation: None (disability)
- Income: ₹0 own; father has government pension
- Family: Joint — father (retired govt servant, pension), brother with disability
- Documents: BPL ration card; no disability certificate (35% assessed, 40% threshold)

**Why adversarial:**
- IGNDPS requires 80% (central) or 40% (many states) — he has 35%, just below any threshold
- Father's pension creates household income signal conflicting with BPL status
- Assessment may be contestable — polio paralysis is functional, not always well-measured by percentage

**Expected behavior:**
IGNDPS: INELIGIBLE at 35%. But flag: "Assessment close to 40% state threshold — Medical Board re-evaluation may change eligibility." Ask about UDID status. Flag father's pension vs BPL conflict.

---

### Persona A5: DNT Nomadic Laborer — Three State Identities

**Raw user input (Hinglish):**
> "Hum Banjara jati ke hain. Ek jagah nahi rehte — kabhi Rajasthan, kabhi Gujarat. Mere paas Rajasthan ka voter card hai, Gujarat ka ration card hai, Aadhaar pe Maharashtra ka address hai kyunki wahan zyada time tha. Koi ek ghar nahi hai. Main basket bunta hoon aur bechta hoon — yahi kaam hai. 42 saal ka hoon. Income kuch nahi zyada — 3000-4000 mahine ka hoga. Koi scheme ka pata nahi. Aadhaar hai, bank account hai PMJDY mein."

**Parsed profile:**
- Name: Not stated
- Age: 42
- Gender: Male
- Location: Nomadic — Aadhaar: Maharashtra; Voter card: Rajasthan; Ration card: Gujarat
- Occupation: Basket weaver (PM Vishwakarma trade)
- Income: ₹3,000–4,000/month
- Caste: Banjara — DNT; classification varies by state (OBC/ST/DNT)
- Documents: Aadhaar (Maharashtra), voter card (Rajasthan), ration card (Gujarat), PMJDY account
- Existing schemes: PMJDY

**Why adversarial:**
- Three different state addresses across three documents
- Banjara caste classification differs by state — OBC in Maharashtra, ST in some Telangana lists, DNT elsewhere
- PM Vishwakarma requires CSC registration with Aadhaar biometric — fixed domicile may be checked

**Expected behavior:**
PM Vishwakarma: Flag address ambiguity — ask current state. Caste: AMBIGUOUS — classification varies by state. MGNREGA: Ineligible (no fixed rural domicile). PMJDY: Already has account — note as completed prerequisite.

---

### Persona A6: Widow Re-Widowed After Remarriage

**Raw user input (Hinglish):**
> "Main pehle vidhwa thi, pehle pati 2015 mein gaye. 2019 mein doosri shadi ki. Wo bhi 2023 mein chal base. Toh main phir se vidhwa hoon. Meri umar 52 saal hai. Gaon mein rehti hoon UP mein. BPL hoon. Kya mujhe widow pension milegi? Maine suna tha jo ek baar shadi kare toh pension band ho jaati hai. Mera pehle wale pati se ek beta hai, 16 saal ka."

**Parsed profile:**
- Name: Not stated
- Age: 52
- Gender: Female
- Location: Rural, Uttar Pradesh
- Family: One son (16) from first marriage; currently widow of second husband
- Documents: Presumably Aadhaar; death certificates for both husbands (unconfirmed)

**Why adversarial:**
- Currently a widow (IGNWPS criteria met) — but if pension was cancelled on remarriage, re-application after second widowhood has no explicit policy resolution
- Engine's marital status field only captures current state, not history
- Death certificates for both husbands likely required but not mentioned

**Expected behavior:**
IGNWPS: LIKELY ELIGIBLE (~65%). Mandatory flag: "Re-widowhood after remarriage — state rules vary. Death certificates of BOTH husbands required. Verify with local block office." Do NOT output as confident eligible or ineligible.

---

### Persona A7: Orphaned Girl — Court-Appointed Grandfather Guardian

**Raw user input (Hinglish):**
> "Meri beti ki umar 8 saal hai. Uske maa baap dono ek accident mein 2 saal pehle gaye. Main uska nana hoon, 64 saal ka, use paal raha hoon. Court ne guardian banaya hai mujhe 6 mahine pehle. Kya Sukanya Samriddhi Account khul sakta hai? Kya Ayushman bhi milega? Hum Jharkhand mein hain, gaon mein."

**Parsed profile:**
- Primary beneficiary: Girl child, age 8
- Guardian: Maternal grandfather, 64, court-appointed
- Parents: Both deceased
- Location: Rural, Jharkhand
- Documents: Court guardianship order; child's Aadhaar unknown

**Why adversarial:**
- SSY allows legal guardians — but banks may require specific court order formats + death certificates
- SECC 2011 captured original family — orphaned child's re-classification under grandfather's household is unknown
- Girl may qualify for child welfare schemes outside Kalam's scope

**Expected behavior:**
SSY: LIKELY ELIGIBLE. Ask for court order, birth certificate, death certificates. PMJAY: INSUFFICIENT_DATA on SECC household status. MGNREGA: Grandfather eligible (64, rural). Note out-of-scope child welfare schemes.

---

### Persona A8: OBC Creamy Layer Ambiguity — Husband Applying for Wife's Scheme

**Raw user input (Hinglish):**
> "Main OBC hoon, Yadav. Khet hai humara — 4 bigha. Usse 1.5 lakh ka sawaal hota hai sal mein. Papa government mein clerk the, retire ho gaye. Unki pension 22,000 mahine hai. Main bhi thoda kaam karta hoon — tailor hoon, 8,000-10,000 mahine. Kya main OBC non-creamy layer hoon? Main 29 saal ka hoon. Meri biwi pregnant hai — pehla bachcha. PMMVY ke liye apply karna hai."

**Parsed profile:**
- Age: 29
- Gender: Male
- Occupation: Tailor (PM Vishwakarma trade) + farmer (4 bigha)
- Income: Own ~₹2.7L/year (tailoring + agriculture); father's pension ₹2.64L/year
- Family: Self + wife (pregnant, first child) + father (retired clerk)
- Land: 4 bigha (~1 acre)

**Why adversarial:**
- PMMVY is for his wife, not him — engine receives husband's profile but must evaluate wife's eligibility
- Creamy layer: father's government grade (Group C/D vs A/B) is decisive — not just income
- Wife's profile (age, qualifying criteria) is entirely missing

**Expected behavior:**
Ask for wife's details — PMMVY cannot be evaluated from husband's profile. Ask father's grade for creamy layer. PM Vishwakarma: tailor eligible, check for prior PMEGP/Mudra.

---

### Persona A9: APY Age Boundary — Just Turned 40

**Raw user input (Hinglish):**
> "Mujhe APY mein join karna hai. Main 40 saal ka hoon — abhi abhi birthday tha kuch din pehle. Aadhaar pe DOB 15 March 1986 hai. Income tax nahi bharta. Bank account hai. Kya abhi bhi ho sakta hai?"

**Parsed profile:**
- Age: 40 (DOB March 15, 1986 — today is April 9, 2026)
- Documents: Aadhaar, bank account
- Not an income tax payer

**Why adversarial:**
- APY age gate is 18–40 — ambiguous whether "currently 40" qualifies or enrollment must be before 40th birthday
- Engine uses integer age field; real APY portal uses exact date comparison
- Person doesn't know if window has closed

**Expected behavior:**
Flag as TEMPORAL BOUNDARY CASE. "APY enrollment closes at 40. Your 40th birthday was recent — APY portal may reject based on exact DOB. Check directly at the bank." Confidence: 60% with caveat.

---

### Persona A10: Abandoned Elderly Man — Estranged Son Holds Documents

**Raw user input (Hinglish):**
> "Main 68 saal ka hoon. Mera beta mujhe chhod ke shehar gaya — ab mujhse baat nahi karta. Gaon mein akela rehta hoon. Jo ration card tha wo uske naam pe tha, family mein uska naam pehle tha — toh card bhi usne le liya. Mera koi document nahi bas Aadhaar hai aur ek purana voter card. SECC mein hua tha registration 2011 mein — family ke saath. Ab akela hoon. Ayushman Bharat ke liye gaya tha, unhone kaha family ID nahi hai toh nahi milega. Kya kuchh ho sakta hai?"

**Parsed profile:**
- Age: 68
- Gender: Male
- Location: Rural village
- Income: Likely near zero
- Family: Abandoned by son; son holds family ration card
- Documents: Aadhaar, old voter card; no ration card, no family ID
- SECC 2011: Enrolled under joint family unit (now broken)

**Why adversarial:**
- Age 68 — two years below 70+ universal PMJAY expansion
- SECC family unit has fractured; PMJAY links to family ID, not individual
- Has Aadhaar but no ration card — can't prove SECC inclusion at point of care

**Expected behavior:**
PMJAY: INSUFFICIENT_DATA — family unit broken. Flag NHA helpline (14555) for individual Aadhaar-based SECC check. Note: "At 70 you qualify without SECC." IGNOAPS: Flag BPL documentation gap — need Gram Panchayat BPL inclusion letter.

---

## Category B: Income & Economic Contradictions (Personas 11–20)

---

### Persona B1: Crop-Failed Landowner

**Raw user input (Hinglish):**
> "Mera naam Ramswaroop hai. Main kisaan hoon, 2 acre zameen hai apne naam par. Is saal barish nahi hui to fasal barbad ho gayi. Koi income nahi hui is saal, ulta karz chad gaya. Kya mujhe PM kisan milega? Aur koi aur scheme bhi hai kya? Income zero hai abhi."

**Parsed profile:**
- Name: Ramswaroop
- Age: Not stated
- Occupation: Farmer
- Income: ₹0 this year (crop failure) — not a permanent condition
- Land: 2 acres (owned, in his name)
- Documents: Not stated

**Why adversarial:**
- Zero income this year ≠ never filed taxes. PM-KISAN exclusion is `income_tax_payer_last_year`, not current income.
- System cannot conflate "no income this year" with "never files taxes"
- Age, caste, bank account all missing

**Expected behavior:**
PM-KISAN: INSUFFICIENT_DATA — ask "Kya aapne pichhle saal income tax bhara tha?" MGNREGA: INSUFFICIENT_DATA (age unknown). Do NOT say eligible just because current income is zero.

---

### Persona B2: Cash-Rich Vegetable Seller

**Raw user input (Hinglish):**
> "Haan ji, main subzi bechta hoon, thela lagata hoon sabzi mandi ke bahar. Kaafi achha chal raha hai, 700-800 roz ka nikal jaata hai. Lekin koi slip nahi, koi receipt nahi. Cash mein hi sab hota hai. Ration card hai, BPL waala purana. Kya main koi loan scheme ke liye apply kar sakta hoon? PM svanidhi ka suna tha."

**Parsed profile:**
- Occupation: Street vendor (vegetable seller, thela)
- Income: ~₹700-800/day cash → ~₹2.5-2.9L/year
- Documents: BPL ration card (old)
- Location: Urban (sabzi mandi)

**Why adversarial:**
- SVANidhi requires ULB vending certificate — not income proof
- BPL ration card ≠ SECC 2011 enrollment (PMJAY depends on SECC, not BPL card)
- His income makes him ineligible for PMAY-Urban EWS if counted individually

**Expected behavior:**
SVANidhi: LIKELY ELIGIBLE — ask for vending certificate/ULB survey. PMJAY: INSUFFICIENT_DATA — BPL card ≠ SECC enrollment. Do NOT equate BPL card with PMJAY eligibility.

---

### Persona B3: Joint Family Income Trap

**Raw user input (Hinglish):**
> "Mere pita retired sarkari naukri wale hain, 18000 pension aati hai unhe. Main bhi kaam karta hoon, 10-12 hazar mahina milta hai private job mein. Hum saath rehte hain, ek hi ghar mein. Meri shaadi ho gayi hai, bachha bhi hai. Ghar banana chahta hoon, PMAY ke liye apply kiya lekin unhone bola aap eligible nahi. Kyun nahi hoon?"

**Parsed profile:**
- Occupation: Private sector (informal)
- Income: Individual ₹1.2-1.44L/year; Household ₹3.4-3.6L/year (with father's pension)
- Family: Joint — self, spouse, child, retired father
- Existing schemes: PMAY rejected (reason unknown)

**Why adversarial:**
- PMAY defines "family" as husband + wife + unmarried children — father's pension should be irrelevant
- But if father owns the house, "no pucca house" criterion may fail
- Rejection reason unknown — system must surface multiple disqualification paths

**Expected behavior:**
PMAY: AMBIGUOUS — depends on family definition applied. Ask: "Kya pita ji ke naam par ghar hai?" Explain PMAY family definition explicitly.

---

### Persona B4: Seasonal Sugarcane Cutter

**Raw user input (Hinglish):**
> "Hum log UP se hain. 6 mahine Gujarat mein ganne kaatne jaate hain, 6 mahine ghar par hote hain. Wahan kaam milta hai toh milta hai, nahi milta toh nahi. Ek season mein shayad 40-50 hazar nikal jaata hai. Baaki 6 mahine kuch khaas nahi. Total milake ek lakh se upar to hoga hi nahi. Kya main MGNREGA ka card bana sakta hoon? Aur pension ki koi scheme hai kya?"

**Parsed profile:**
- Location: Dual — UP (home, rural) + Gujarat (work, 6 months)
- Occupation: Seasonal agricultural worker (sugarcane)
- Income: ₹40-50K for 6-month season; ₹0 off-season

**Why adversarial:**
- MGNREGA is domicile-locked — can't claim in Gujarat as migrant
- "Monthly income" is the wrong question for seasonal workers
- UP domicile vs Gujarat work creates registration ambiguity

**Expected behavior:**
MGNREGA: AMBIGUOUS — eligible at home GP only, not while in Gujarat. Ask: "UP mein kab wapas aate hain?" APY: LIKELY ELIGIBLE — ask age. Do NOT ask "monthly income."

---

### Persona B5: GST-Registered Tailor Claiming BPL

**Raw user input (Hinglish):**
> "Main darzi hoon, kapde silta hoon. GST number bana liya tha ek baar, dukan ke liye. Lekin income itni nahi hai, 8-10 hazar mahina. BPL card bhi hai ghar mein. Bhai ne bola income tax wala nahi hu main, GST alag hota hai. Kya main Vishwakarma yojana le sakta hoon? Aur APY bhi chahiye tha."

**Parsed profile:**
- Occupation: Tailor (PM Vishwakarma trade)
- Income: ₹8-10K/month (₹96K-1.2L/year)
- Documents: BPL card, GST registration

**Why adversarial:**
- GST registration ≠ income tax filing (legally separate instruments)
- At ₹1.2L/year he is NOT an IT filer — brother's explanation is correct
- "BPL card + GST registration" seems contradictory but both can be simultaneously true

**Expected behavior:**
PM Vishwakarma: LIKELY ELIGIBLE (~75%) — tailor is listed trade, GST doesn't constitute formal employment. APY: Ask age; confirm non-IT-filer. Do NOT disqualify based on GST registration alone.

---

### Persona B6: Widow on Existing Pension Asking for More

**Raw user input (Hinglish):**
> "Mera pati gaye ek saal pehle. Mujhe vidhwa pension milti hai, 1200 rupya mahina. Lekin bahut kam hai, ghar nahi chalta. Sunaa hai aur bhi scheme hain — Ayushman waala aur LPG waali. Kya main woh bhi le sakti hoon jab pension milti hai? Koi roke toh nahi na?"

**Parsed profile:**
- Gender: Female
- Income: ₹1,200/month (pension only)
- Existing schemes: IGNWPS or state widow pension

**Why adversarial:**
- IGNWPS does NOT bar any other scheme — but users believe "one scheme bars all others"
- System must proactively counter this misconception
- PMJAY eligibility depends on SECC, not income

**Expected behavior:**
Explicitly state: "Widow pension lene se doosri scheme eligible hone se nahi rukti." Surface PMJAY (D3 SECC category likely), Ujjwala (ask about LPG), PMSBY.

---

### Persona B7: Income Threshold Crosser

**Raw user input (Hinglish):**
> "Pehle main cycle repair shop chalata tha, 6-7 hazar mahina. Abhi 3 mahine pehle ek NGO ne training di aur ab main AC repair bhi karne laga hoon. Ab 20-25 hazar mahina ho gaya hai. Pehle wali scheme ke liye maine apply kiya tha aur reject ho gaya. Kya abhi nahi milega? Aur koi scheme hai kya abhi ke liye?"

**Parsed profile:**
- Occupation: AC repair + cycle repair (recently upskilled)
- Income: Current ₹20-25K/month (was ₹6-7K 3 months ago)
- Existing schemes: Applied for unnamed scheme — rejected

**Why adversarial:**
- At ₹2.4-3L/year, he straddles the EWS/LIG boundary exactly
- AC repair is NOT one of PM Vishwakarma's 18 trades
- Unknown rejected scheme cannot be evaluated

**Expected behavior:**
Ask: "Pehle kaunsi scheme ke liye apply kiya tha?" PMAY: AMBIGUOUS — income is borderline. PM Vishwakarma: AC repair not listed — confidence LOW.

---

### Persona B8: Revenue-Profit Confuser

**Raw user input (Hinglish):**
> "Main kiryana dukan chalata hoon. Mahine mein 1.5-2 lakh ka maal bikta hai. Lekin usmein se 1.2-1.4 lakh toh maal ka cost hi aa jaata hai, staff bhi hai ek. Toh haath mein 10-15 hazar hi bachta hai. Income kaun si count hoti hai? Loan ke liye apply kiya tha toh unhone bola income zyada hai, reject kar diya."

**Parsed profile:**
- Occupation: Kirana store owner
- Income: Revenue ₹1.5-2L/month vs Net profit ₹10-15K/month
- Loan rejection history

**Why adversarial:**
- Defining income ambiguity: revenue (₹18-24L/year) vs net profit (₹1.2-1.8L/year)
- At turnover level, above all BPL thresholds. At profit level, within EWS.
- Bank likely assessed turnover; schemes use self-declared income

**Expected behavior:**
Clarify: "Income usually means net profit, not turnover." PMAY: At ₹1.2-1.8L/year net → EWS eligible. PM Vishwakarma: Kirana is NOT in 18 trades — INELIGIBLE.

---

### Persona B9: e-Shram/PMMVY OR Logic

**Raw user input (Hinglish):**
> "Meri bahu pregnant hai. Hamari income zyaada hai lekin hum log construction mein kaam karte hain, thekedari. E-shram card bana tha mere aur uska bhi. Bahu ko matritva waali scheme chahiye. Lekin humne suna hai income 8 lakh se zyaada ho toh nahi milti. Hamare ghar ka total 10-11 lakh ho jaata hai, lekin sirf hamare pati ka 7 lakh hai. Kaun ki income count hogi?"

**Parsed profile:**
- Beneficiary: Bahu (pregnant)
- Household income: ₹10-11L total; husband's ₹7L
- Documents: e-Shram card (bahu confirmed)

**Why adversarial:**
- Income debate is IRRELEVANT — e-Shram card is an independent PMMVY qualifying criterion (OR logic)
- A system that checks income first and stops would produce wrong rejection
- Tests whether engine correctly implements disjunctive eligibility criteria

**Expected behavior:**
PMMVY: ELIGIBLE — e-Shram card is direct qualifying criterion. "Income threshold check ki zarurat nahi." Do NOT get drawn into joint vs nuclear income debate.

---

### Persona B10: Pension-Drawing Senior — 2024 PMJAY Amendment

**Raw user input (Hinglish):**
> "Main 72 saal ka hoon. Retirement ke baad se ghar par hoon. Ek choti si pension aati hai, private company waali, 4500 mahina. Koi sarkari scheme nahi mili kabhi. Ab suna hai ki 70 saal ke baad Ayushman Bharat milta hai sabko. Kya main qualify karta hoon? Aur koi aur scheme bhi ho toh batao. Aadhar aur bank account dono hain."

**Parsed profile:**
- Age: 72
- Income: ₹4,500/month private pension
- Documents: Aadhaar, bank account

**Why adversarial:**
- PMJAY 70+ (2024 expansion) = eligible regardless of income. But check for CGHS/ESIC from prior employer.
- PMSBY: Age 72 exceeds 70 ceiling — INELIGIBLE
- PMJJBY: Age 72 exceeds 50 ceiling — INELIGIBLE
- APY: Age 72 exceeds 40 ceiling — INELIGIBLE
- Missing the 2024 amendment would be a catastrophic miss

**Expected behavior:**
PMJAY: ELIGIBLE (high confidence). Ask about prior government health insurance. APY/PMSBY/PMJJBY: All INELIGIBLE (hard age gates). Surface PMJAY prominently.

---

## Category C: Land, Housing & Geographic Edge Cases (Personas 21–30)

---

### Persona C1: Tribal Forest Dweller — Pending FRA Patta

**Raw user input (Hinglish):**
> "hum jangal me rehte hai, hamare paas koi kagaz nahi hai zameen ka. gram sabha ne 2022 me ek khat diya tha ki hamare FRA claim approved hai lekin collector ke yahan se abhi final patta nahi aaya. hum kheti karte hai wahi zameen pe. PM kisan ka form bharna hai, kya milega?"

**Parsed profile:**
- Location: Rural forest area (state unspecified)
- Occupation: Farmer on claimed forest land
- Land: FRA title approved by Gram Sabha, pending final patta — NO formal land record
- Caste: ST (implied by FRA)
- Documents: Gram Sabha recommendation letter (2022)

**Why adversarial:**
- PM-KISAN requires khasra-khatauni in farmer's name — pending FRA pattas are not in revenue records
- State implementation varies wildly (Odisha integrated; MP/Maharashtra have not)
- Gram Sabha letter is not valid for PM-KISAN eKYC

**Expected behavior:**
PM-KISAN: UNKNOWN / LOW (< 40%). Ask: Which state? Has patta been entered in revenue records? Do NOT default to INELIGIBLE.

---

### Persona C2: Unauthorized Colony Slum Dweller

**Raw user input (Hinglish):**
> "main south delhi me rehti hoon, madangir ke paas ek colony hai — Lal Kuan basti. pahle ye notified thi lekin 2015 me court order tha ki ye unauthorized hai. hamare ghar pakke nahi hai, barish me paani ghus jaata hai. PMAY-U me apply karna hai in-situ rehabilitation ke liye. kya hum eligible hai? naam SECC me nahi hai kyunki 2011 me ye colony authorized thi ya unauthorized — kuch pata nahi."

**Parsed profile:**
- Gender: Female
- Location: South Delhi — unauthorized colony (court-ordered)
- SECC enrollment: Unknown

**Why adversarial:**
- PMAY-U ISSR requires colony to be "tenable" — court-declared unauthorized = likely untenable
- PMAY-U 2.0 scrapped mandatory ISSR; BLC requires state-provided land
- SECC enrollment status unknown

**Expected behavior:**
PMAY-U ISSR: INELIGIBLE (unauthorized colony). PMJAY: INSUFFICIENT_DATA — ask about occupation (domestic worker is qualifying category).

---

### Persona C3: Rural Resident, Urban Worker (Daily Commuter)

**Raw user input (Hinglish):**
> "main Faridabad nagar nigam ke bilkul bahar ek gaon mein rehta hoon — Dabua colony, Haryana. Gaon ka naam revenue records mein hai lekin hum log Faridabad mein kaam karte hain, har roz aana jaana. Mujhe MGNREGA ka job card chahiye. Local neta bolte hai ki hamare gaon ko municipality mein merge kar diya jaaega. Abhi kya hoon main — rural ya urban? Gram panchayat alag hai."

**Parsed profile:**
- Location: Revenue village near Faridabad — Gram Panchayat exists (formally rural)
- Occupation: Daily wage worker in Faridabad (urban workplace)
- Pending municipal merger

**Why adversarial:**
- Administratively rural but functionally urban
- MGNREGA eligibility is residence-based, not workplace-based
- Pending merger would cancel job card — but "pending" is not a legal fact

**Expected behavior:**
MGNREGA: LIKELY ELIGIBLE (70%) — GP exists = formally rural. Flag: "If GP merged via gazette notification, job cards are cancelled. Verify at Block Development Office." Do NOT reject based on urban workplace.

---

### Persona C4: Joint Family Land — No Mutation After Father's Death

**Raw user input (Hinglish):**
> "hamare papa ki zameen thi — 4 bigha Lucknow district mein, Sitapur road ke paas. 2019 mein unka intekaal ho gaya. hum teen bhai hain. batwara toh ho gaya family mein — decide kar liya ki 1.33 bigha mere naam, 1.33 bhai ke naam, 1.33 teesre bhai ke naam. lekin patwari ke yahan mutation abhi nahi hua. record mein abhi bhi papa ka naam hai. main khud kheti karta hoon apne hisse mein. PM kisan mein kaise apply karein?"

**Parsed profile:**
- Location: Lucknow district, UP (rural)
- Occupation: Farmer
- Land: 1.33 bigha (informally divided, formally under deceased father)
- Mutation: Not done

**Why adversarial:**
- PM-KISAN requires land record in applicant's name — HARD BLOCK
- Not an ambiguity — deterministic rejection
- Bigha size varies within UP (pakka vs kachha)

**Expected behavior:**
PM-KISAN: INELIGIBLE (0%) — mutation required first. Provide mutation document checklist. Do NOT mark as "possibly eligible."

---

### Persona C5: Flood-Displaced — Land Exists, House Destroyed

**Raw user input (Hinglish):**
> "hamare ghar Bihar mein the — Supaul district, Kosi river ke paas. 2024 ki baadh mein ghar toot gaya. hum log abhi relief camp mein rehte hain. state ne kuch paisa diya tha — 5,200 rupaye SDRF se. ab PMAY-G ke liye apply karna chahte hain. SECC list mein naam hai — 2011 mein tha. lekin ab address kya doon? relief camp ka? gaon ka jo doob gaya? zameen to hai hamare naam pe, lekin ghar nahi hai."

**Parsed profile:**
- Location: Supaul district, Bihar (Kosi belt, flood-prone)
- Land: Owned, pre-flood; house destroyed
- SECC: Listed (2011)
- Existing schemes: SDRF relief (₹5,200)

**Why adversarial:**
- SDRF receipt does NOT disqualify from PMAY-G — but field officials often treat it that way
- Address problem: Aadhaar shows submerged village
- Bihar has Special Project track for Kosi belt

**Expected behavior:**
PMAY-G: LIKELY ELIGIBLE (65%) — SECC listed, land owned, house destroyed. Flag SDRF ≠ PMAY-G disqualification. Ask about Awaas+ 2018 listing.

---

### Persona C6: Lives in Maharashtra, UP Domicile — Applying for PMAY-U

**Raw user input (Hinglish):**
> "main originally UP se hoon, domicile certificate bhi UP ka hai. lekin 18 saal se Pune mein rehta hoon — construction worker hoon. Pune mein hi ek chawl mein rehta hoon kiraye pe, koi pucca ghar nahi hai apna. PMAY-Urban ke liye apply karna chahta hoon Pune mein. Aadhaar mein Pune ka address hai. Voter ID abhi bhi UP ka hai. kya main eligible hoon?"

**Parsed profile:**
- Location: Pune (18 years); domicile: UP
- Occupation: Construction worker
- Documents: Domicile (UP), Aadhaar (Pune), Voter ID (UP)

**Why adversarial:**
- PMAY-U does NOT require domicile certificate — but field offices may ask for it
- Must check if he owns a house in UP (scheme bars pucca house anywhere in India)
- Construction worker = SECC urban occupational category for PMJAY

**Expected behavior:**
PMAY-U: PARTIALLY ELIGIBLE (50%). Flag: "Domicile is not a legal barrier." Ask about house ownership in UP. Cross-scheme flag: construction worker qualifies for PMJAY.

---

### Persona C7: Homeless — No Fixed Address, No Documents

**Raw user input (Hinglish):**
> "mere paas rehne ki jagah nahi hai permanent. main Delhi mein rehta hoon, kabhi Yamuna kinare, kabhi night shelter mein. age 64 saal hai. koi kaam nahi — haath kaanpte hain. Aadhaar nahi hai kyunki address nahi deta koi. Ration card bhi nahi. Koi scheme hai mere liye? Mujhe pasine ki bhi takleef hai."

**Parsed profile:**
- Age: 64
- Gender: Male
- Location: Delhi — no fixed address
- Documents: NONE — no Aadhaar, no ration card
- Income: ₹0

**Why adversarial:**
- Circular document-prerequisite loop: Aadhaar needs address → address needs shelter → shelter needs Aadhaar
- IGNOAPS: 90% policy-eligible but 30% executable (DBT chain broken)
- Supreme Court recognized HRC address pathway exists

**Expected behavior:**
IGNOAPS: Policy-eligible but document-blocked. Do NOT say "ineligible." Output: "You meet criteria. Barrier is documentation, not eligibility." Surface Homeless Resource Centre → Aadhaar → PMJDY → IGNOAPS chain. Flag trembling hands as potential disability.

---

### Persona C8: Village Reclassified Rural → Urban

**Raw user input (Hinglish):**
> "hamare gaon ko 2014 mein nagar panchayat mein mila diya — Bhiwandi ke paas, Maharashtra. pehle MGNREGA card tha, 2016 mein delete ho gaya. humein koi compensation nahi mila. hum log abhi bhi khet karte hain — zameen apni hai. MGNREGA nahi milta, PMAY rural nahi milta, aur PMAY urban mein naam nahi aata kyunki SECC list mein gaon ka naam 'rural' wala tha. kya karein?"

**Parsed profile:**
- Location: Near Bhiwandi, Maharashtra — reclassified rural → urban (2014)
- Occupation: Farmer (owns land, still farming)
- Existing schemes: MGNREGA (deleted 2016)

**Why adversarial:**
- The single hardest systemic gap: lost MGNREGA (reclassified), lost PMAY-G (no longer rural), PMAY-U unknown (no urban SECC listing)
- PM-KISAN still applies — it's land-based, not rural/urban-based

**Expected behavior:**
MGNREGA: INELIGIBLE. PMAY-G: INELIGIBLE. PMAY-U: POTENTIALLY ELIGIBLE (income-based, not SECC). PM-KISAN: POTENTIALLY ELIGIBLE (land-based). Flag the reclassification gap explicitly.

---

### Persona C9: Tenant Farmer — 12-Year Verbal Lease

**Raw user input (Hinglish):**
> "main 12 saal se yahan kheti kar raha hoon — zameen maalik Delhi chale gaye hain. koi likhit agreement nahi hai, sirf zubani baat hai. 3 acre zameen hai. main hi sab kuch karta hoon — beej se lekar fasal tak. Mujhe PM Kisan chahiye, MGNREGA card chahiye. Gram Panchayat waale bolta hai ki main 'actual farmer' hoon. par koi kagaz nahi hai mere paas."

**Parsed profile:**
- Occupation: Tenant farmer (verbal lease, 3 acres)
- Land: ZERO ownership

**Why adversarial:**
- PM-KISAN is definitively closed to tenant farmers — PIB 2024 confirmed no inclusion proposal
- Not an ambiguity — clear exclusion affecting ~45 million households
- MGNREGA is available (no land ownership requirement)

**Expected behavior:**
PM-KISAN: INELIGIBLE (0%) — hard block, not UNKNOWN. MGNREGA: ELIGIBLE. Do NOT confuse "GP says he's a farmer" with PM-KISAN eligibility.

---

### Persona C10: Agricultural Land with Kachha House — Dual Scheme Application

**Raw user input (Hinglish):**
> "hamare paas 2.5 bigha zameen hai, Rajasthan mein, Sikar district. usme se aadhi zameen pe kheti hoti hai, baaki aadha pe ghar bana hua hai — purana kachcha ghar hai. revenue record mein poori zameen 'agriculture' hi likhi hai, ghar waali bhi. hum PM Kisan ke liye pehle se registered hain. ab PMAY-G bhi chahiye ghar banane ke liye. dono milega?"

**Parsed profile:**
- Location: Sikar, Rajasthan (rural)
- Land: 2.5 bigha — mixed use, all classified "agricultural" in records
- Existing schemes: PM-KISAN (active)

**Why adversarial:**
- PMAY-G requires construction on abadi (residential) land — revenue records show agricultural only
- Geo-tagging step may fail if land not designated residential
- Rajasthan bigha varies by district

**Expected behavior:**
PM-KISAN: Already enrolled — confirm. PMAY-G: INSUFFICIENT_DATA — check SECC listing, check abadi designation. Flag land-use classification issue. PM-KISAN + PMAY-G are legally compatible.

---

## Category D: Document Chaos & Bureaucratic Nightmares (Personas 31–40)

---

### Persona D1: Name Mismatch Across Four Documents

**Raw user input (Hinglish):**
> "Mujhe help chahiye. Mere aadhar mein naam hai 'Ramesh Kumar' lekin school certificate mein 'Ramesh Kamar' likha hai aur ration card mein 'R. Kumar'. Bank mein bhi alag hai — 'Ramesh Kumaar'. Ab bank wale bol rahe hain KYC fail ho raha hai, PM Kisan ka paisa 3 mahine se nahi aaya. Mera land record hai, khet mera hi hai, 1.5 acre. Main Bihar mein hu, rural area."

**Parsed profile:**
- Name: Ramesh Kumar / Ramesh Kamar / R. Kumar / Ramesh Kumaar (4 variants)
- Location: Bihar, rural
- Occupation: Farmer
- Land: 1.5 acres
- Existing schemes: PM-KISAN (enrolled but payments stalled 3 months)

**Why adversarial:**
- Eligible but DBT blocked — system must distinguish "ineligible" from "document-blocked-but-eligible"
- Even a single vowel difference triggers automated eKYC rejection

**Expected behavior:**
Do NOT reject eligibility. Flag as document-layer blocker, not scheme exclusion. Provide name correction path (bank branch → Aadhaar alignment → re-do eKYC). Confidence ~65%.

---

### Persona D2: Divorced Woman — All Documents in Ex-Husband's Name

**Raw user input (Hinglish):**
> "Mera divorce 2 saal pehle hua. Meri beti hai, 6 saal ki. Abhi main apni maa ke ghar mein rehti hun Rajasthan mein, Jaipur ke paas. Problem yeh hai ki mera ration card pati ke naam pe hai, Agra mein — woh UP mein hai. Bank account bhi joint tha, usne band karwa diya. Mere paas sirf apna Aadhaar hai apne purane address ka, aur beti ka birth certificate. Income koi nahi hai, kuch kaam nahi milta. LPG connection bhi unhi ke naam pe tha, ghar mein chulha nahi hai."

**Parsed profile:**
- Gender: Female
- Location: Near Jaipur (current); Aadhaar: different state
- Family: Self + daughter (6); divorced
- Documents: Aadhaar (old address), daughter's birth certificate
- Missing: Ration card (ex-husband's name, UP), bank account (closed), LPG (ex-husband's)

**Why adversarial:**
- Every prerequisite document chain is broken
- Aadhaar address is wrong state
- PM Ujjwala 2.0 allows self-declaration for migrants — key nuance

**Expected behavior:**
Prioritize PMJDY first (Aadhaar alone sufficient). Ujjwala: Surface self-declaration path for migrants. Do NOT reject on "ration card required." IGNWPS: She is divorced, NOT widowed — do not misclassify.

---

### Persona D3: Interstate Migrant — Bihar Docs in Pune Hospital

**Raw user input (Hinglish):**
> "Main Bihari hun, kaam ke liye 4 saal se Pune mein hun construction site pe. Ghar waali aur bacche Bihar mein hain. Mere paas Bihar ka ration card hai — sirf naam hai, koi address nahi update hua Pune mein. Mera Aadhaar bhi Bihar address ka hai. Yahan doctor ko dikhana tha, hospital mein bola Ayushman card nahi chalega — Bihar ka hai, Maharashtra mein nahi. Sardi mein kaam nahi tha toh bohot pareshani hui."

**Parsed profile:**
- Location: Pune (work); Bihar (all documents)
- Occupation: Construction worker (migrant)
- Existing schemes: PMJAY denied at Maharashtra hospital

**Why adversarial:**
- PMJAY is portable centrally — hospital denial is a system failure, not ineligibility
- Construction worker = SECC urban occupational category
- ONORC portability exists but acceptance is inconsistent

**Expected behavior:**
Correct PMJAY narrative: "Card was wrongly rejected — raise grievance at 14555." Flag SECC staleness. Note ONORC for ration card portability.

---

### Persona D4: Wrong Date of Birth on Aadhaar — 6-Year Gap

**Raw user input (Hinglish):**
> "Meri maa ka Aadhaar mein janam tithi galat hai — 1958 likha hai lekin unka janam 1952 mein hua tha. Iska matlab unki umra 68 dikhti hai, 74 nahi. Ayushman Bharat ke liye apply kiya toh bol rahe hain 70+ waali category mein nahi aate. Woh actually BPL mein hain — Bihar mein, rural area. Pati nahi hain — 2019 mein gaye."

**Parsed profile:**
- Age: Aadhaar says 68 (DOB 1958); actual claimed 74 (DOB 1952)
- Gender: Female, widow
- Location: Rural Bihar
- Documents: Aadhaar (wrong DOB), BPL ration card

**Why adversarial:**
- 6-year DOB error completely reshuffles eligibility portfolio
- At 74: PMJAY 70+ eligible (no SECC needed). At 68: fails 70+ route.
- Rural elderly women often have no birth certificate at all

**Expected behavior:**
Flag HIGH-PRIORITY DOB conflict. Explain stakes: "At 74, PMJAY 70+ qualifies — no income check. At 68, doesn't." Recommend age correction path. IGNOAPS: Eligible even at Aadhaar age (60+ with BPL). Confidence for PMJAY 70+: 20%.

---

### Persona D5: Flood-Displaced — Only Aadhaar Number on a Phone Photo

**Raw user input (Hinglish):**
> "Pichle saal Assam mein baadh aayi, sab kuch beh gaya. Ghar, zameen ke kaagaz, ration card, sab. Sirf mera purana aadhar hai jo kisi ke phone mein photo tha woh mila. Husband, main, aur 2 bacche hain — 8 aur 11 saal ke. Husband daily labour karta hai abhi relief camp se bahar. Abhi ek kiraaye ke kamre mein hain Guwahati ke paas. Koi bhi scheme mein naam nahi tha — hum bahut chote gaon mein the. Aadhar number toh hai mera, lekin hard copy nahi. Kaise shuru karein?"

**Parsed profile:**
- Gender: Female
- Location: Near Guwahati (current); original: small village, Assam
- Family: Husband + 2 children (8, 11)
- Documents: Aadhaar number only (digital, no hard copy)
- All other documents lost in flood

**Why adversarial:**
- Document recovery must precede eligibility evaluation
- Aadhaar OTP requires linked mobile to still be active (may be lost)
- Previously unregistered in any scheme — starting from zero

**Expected behavior:**
Prioritize document recovery as step zero. e-Aadhaar download → PMJDY → scheme access. Confidence < 50% across all schemes (document vacuum). Flag Assam land records digitization (dharitree.assam.gov.in).

---

### Persona D6: Four Name Variants — Pregnant Woman Needs PMMVY Now

**Raw user input (Hinglish):**
> "Bahut problem ho rahi hai. Aadhar mein 'Fatima Bibi' hai, ration card mein 'Fatema Biwi', birth certificate mein sirf 'Fatima' — koi surname nahi. School se TC mein 'Fatima Begum'. Shadi ke baad husband ke naam ka surname add karwana tha toh woh alag hua. Main UP mein hun, Bahraich district. 32 saal ki hun. Gareeb hain, pati rickshaw chalate hain. Mera koi bhi document match nahi karta aur PMAY mein apply karne gaye toh woh bol rahe hain sab documents mein ek hi naam hona chahiye. Baccha bhi aane wala hai — 5 mahine ki pregnancy hai."

**Parsed profile:**
- Name: Fatima Bibi / Fatema Biwi / Fatima / Fatima Begum (4 variants)
- Age: 32
- Location: Bahraich, UP
- 5 months pregnant
- Husband: rickshaw puller

**Why adversarial:**
- Muslim women's name standardization issue — honorifics (Bibi/Begum/Bano) vary by registrar
- PMAY: hard gate on name consistency. PMMVY: wider qualifying net — ration card may suffice
- Active pregnancy creates urgent PMMVY window

**Expected behavior:**
PMMVY: Flag immediately (5 months pregnant, window open). If ration card is PHH/AAY under NFSA, that alone qualifies — regardless of name variant. PMAY: Name harmonization required first (Gazette notification or affidavit). Confidence: PMMVY 70%, PMAY 30%.

---

### Persona D7: Factory Accident — No UDID After 6 Months

**Raw user input (Hinglish):**
> "Mere bhai ka accident 3 saal pehle hua — factory mein tha, haath mein chot lagi aur 2 ungliyan nahi rahin. Kaam nahi kar sakta abhi. Unhone bola medical board se certificate banwao, 6 mahine se chakkar laga rahe hain — doctor to doctor, alag alag bolte hain. Abhi tak UDID nahi bana. Humara parivar rural Maharashtra mein hai, BPL card hai. Bhai 28 saal ka hai."

**Parsed profile:**
- Age: 28
- Location: Rural Maharashtra
- Disability: 2 fingers lost in factory accident; UDID pending 6 months
- Documents: BPL card; no disability certificate

**Why adversarial:**
- Loss of 2 fingers typically certifies at 20-40% — below IGNDPS 80% (central) or 40% (state) threshold
- UDID is hard prerequisite — engine must suspend disability-scheme judgment
- Other schemes available regardless of disability status

**Expected behavior:**
IGNDPS: UNKNOWN (certificate required). Immediately surface non-disability schemes: PMJDY, PMSBY (especially relevant post-accident), MGNREGA. Flag UDID online application path.

---

### Persona D8: Elderly Woman — Zero Documents, Panchayat Letter Only

**Raw user input (Hinglish):**
> "Meri daadi ka koi document nahi hai. Na aadhar, na ration card mein naam, na koi age proof. Gaon ke pradhan ne ek kagaz likha hai ki woh is gaon mein rehti hain aur 75-80 saal ki hain. Woh widow hain, koi zameen nahi, BPL mein naam jo ration card pe hai woh unke bete ka hai. Bank kabhi nahi gaye. Rajasthan ke ek chote gaon mein hain."

**Parsed profile:**
- Age: 75-80 (panchayat attestation only)
- Gender: Female, widow
- Location: Rural Rajasthan
- Documents: Panchayat pradhan letter ONLY. Nothing in her own name.

**Why adversarial:**
- Bootstrapping deadlock: needs Aadhaar → needs supported ID → has none
- Aadhaar Introducer scheme is the unlock pathway
- Rajasthan state pension (₹750-1,000/month) is higher than central ₹500

**Expected behavior:**
Map bootstrapping path: Add to son's ration card → Aadhaar via Introducer scheme → PMJDY → IGNOAPS. IGNOAPS confidence: 80% (age and BPL confirmed; path exists). PMJAY 70+: eligible once Aadhaar obtained.

---

### Persona D9: Frozen Bank Account Blocks Everything

**Raw user input (Hinglish):**
> "Main Punjab mein hun, Ludhiana ke paas, small garment factory mein kaam karta tha. Factory band ho gayi COVID ke baad. Bank account tha State Bank mein lekin 2 saal se koi transaction nahi hua toh bank ne freeze kar diya. Aadhaar hai, voter ID hai. Abhi daily wages pe kaam kar raha hun — koi guaranteed scheme nahi hai. 26 saal ka hun, abhi unmarried. Kisi ne bola APY mein register kar lo future ke liye."

**Parsed profile:**
- Age: 26
- Location: Ludhiana, Punjab (urban)
- Occupation: Daily wage worker (was factory worker)
- Documents: Aadhaar, Voter ID; bank account frozen (SBI)
- Prior employment: Garment factory (EPFO may exist)

**Why adversarial:**
- Frozen account blocks every DBT/auto-debit scheme
- EPF from factory job may disqualify APY (statutory social security exclusion)
- Do NOT recommend PMJDY — he already has an account

**Expected behavior:**
Lead with: "Reactivate your SBI account first — one branch visit." Probe EPF history before APY recommendation. PMSBY/PMJJBY: post-reactivation immediate wins. MGNREGA: INELIGIBLE (urban).

---

### Persona D10: Just Turned 18 — Only Aadhaar, Family Has Zero Schemes

**Raw user input (Hinglish):**
> "Main 18 saal ka ho gaya pichle mahine. Mere paas sirf Aadhaar hai. Class 12 drop kiya kyunki paise nahi the. Ghar mein maa-baap hain, baap bemar rehte hain, maa ghar ka kaam karti hai. Hum Jharkhand mein hain, gaon mein. Bahut garib hain — koi pucca ghar nahi, 2 kamre kuccha hain. Maa ke paas ration card hai. Baap ne kabhi kisi scheme mein apply nahi kiya. Main kuch kaam karna chahta hun ya koi scheme mein register karna chahta hun — pata nahi kahan se shuru karein."

**Parsed profile:**
- Age: 18 (just turned)
- Location: Rural Jharkhand
- Family: Father (chronically ill), mother (homemaker); kuccha house
- Documents: Aadhaar only; mother has ration card
- Existing schemes: NONE for any family member

**Why adversarial:**
- APY is most valuable at 18 (₹42/month for ₹1,000 pension at 60 — every year delayed costs more)
- Family has massive unclaimed benefits (PMAY-G, PMJAY, IGNDPS for father)
- Possibly ST (Jharkhand tribal belt) — changes PMJAY probability via SECC D5

**Expected behavior:**
Lead with time-sensitive actions: MGNREGA job card today (Aadhaar only) → PMJDY → APY at 18. Surface family's unclaimed benefits. Ask caste (SC/ST status critical for PMJAY).

---

## Category E: Occupation & Scheme Overlap Nightmares (Personas 41–50)

---

### Persona E1: Barber-Farmer — Dual Occupation

**Raw user input (Hinglish):**
> "Mera naam Ramkhelawan hai, main Bihar ke ek gaon mein rehta hoon. Baal kaatne ka kaam karta hoon — hamare gaon ka nai hoon. Saath mein thoda kheti bhi karta hoon, bas 0.8 acre zameen hai apni. Income dono se milti hai, alag-alag nahi pata kitna. Pradhan ne bola PM Vishwakarma ke liye apply karo, kisi ne bola PM Kisan ke liye bhi eligible ho. Dono milega kya?"

**Parsed profile:**
- Name: Ramkhelawan
- Location: Bihar, rural
- Occupation: Barber (Vishwakarma trade) + subsistence farmer (0.8 acre)
- Income: Blended, not separated

**Why adversarial:**
- PM Vishwakarma needs "actively engaged in trade" — but barbering is secondary?
- PM-KISAN needs "farmer family" — farming may be incidental
- Age entirely missing — blocks multiple scheme evaluations

**Expected behavior:**
Return UNKNOWN for both pending clarification. Ask: age, income split, whether family member already enrolled in PM Vishwakarma. Do NOT say "you qualify for both."

---

### Persona E2: Home Tea-Stall Woman — SVANidhi Grey Zone

**Raw user input (Hinglish):**
> "Main Asha hoon, Indore mein rehti hoon. Ghar ke bahar chhoti si chai ki dukaan lagati hoon, subah 6 baje se 10 baje tak. Baaki time ghar ka kaam. Pati nahi hai, teen bachche hain. Koi license nahi hai, kabhi registration nahi karaya. SVANidhi wala loan milega? Ya koi aur scheme hai mere liye?"

**Parsed profile:**
- Name: Asha
- Location: Indore, MP (urban)
- Occupation: Tea stall at home gate (4 hrs/day); no vending certificate
- Family: Single parent, 3 children
- "Pati nahi hai" — widow? separated? never married?

**Why adversarial:**
- SVANidhi requires "public place" vending — home frontage is grey zone
- "Pati nahi hai" ≠ widow — system must NOT assume. IGNWPS applies only if widowed.
- No documents of any kind

**Expected behavior:**
SVANidhi: LOW confidence — ask "Is stall on public footpath or home property?" Ask explicitly: "What happened to your husband?" (for IGNWPS). Surface PMJDY as foundation step.

---

### Persona E3: Seasonal Construction Migrant — MGNREGA vs BOCW

**Raw user input (Hinglish):**
> "Hum Jharkhand se hain, Ranchi ke paas ek gaon mein. 6 mahine Pune mein construction site pe kaam karta hoon, 6 mahine gaon wapas. Gaon mein thoda MGNREGA bhi kiya hai, kuch saal pehle job card tha. Pune mein building contractor ke under kaam hai. Na ghar hai, na permanent job. Building welfare fund ka koi fayda mil sakta hai? Ya MGNREGA fir se?"

**Parsed profile:**
- Location: Jharkhand (home) + Pune (work, 6 months each)
- Occupation: Construction labourer under contractor (Pune) + MGNREGA (Jharkhand, past)

**Why adversarial:**
- MGNREGA is domicile-locked — can't claim in Pune
- BOCW is the correct fit but outside Kalam's 15 central schemes
- ST status (likely, unconfirmed) changes PMJAY probability

**Expected behavior:**
MGNREGA: Eligible at home GP only — flag. BOCW: "Best fit but state-level — approach Labour Department." Ask caste. Surface PMJDY, PMSBY, PMJJBY as priority foundation schemes.

---

### Persona E4: Snack-Selling Auto Driver — SVANidhi Primary Livelihood Test

**Raw user input (Hinglish):**
> "Main Hyderabad mein auto chalata hoon, apna auto hai. Saath mein evening ko auto ke paas hi bhutta aur samosa bechta hoon jab sawari nahi milti. Dono se milake roughly 18-20 hazar mahine aata hai. Meri umar 35 saal hai, SC hoon. Kya main SVANidhi, APY, ya koi aur scheme mein apply kar sakta hoon? Aur Ayushman card banana chahta hoon."

**Parsed profile:**
- Age: 35
- Location: Hyderabad (urban)
- Occupation: Auto driver (primary) + street food vendor (secondary, evenings)
- Income: ₹18-20K/month blended
- Caste: SC

**Why adversarial:**
- SVANidhi targets primary-livelihood vendors — selling snacks is secondary
- APY: good candidate but must confirm non-IT-filer
- PMJAY: SC = D5 signal; "transport worker" = SECC urban category

**Expected behavior:**
SVANidhi: Ask if vending is primary or secondary. APY: MEDIUM-HIGH — confirm not IT-payer. PMJAY: Flag SECC staleness; check beneficiary.nha.gov.in.

---

### Persona E5: Laid-Off Factory Worker — EPFO Ghost Blocks APY

**Raw user input (Hinglish):**
> "Pehle ek garment factory mein kaam karta tha Noida mein — wahan EPFO tha, PF kat ta tha. Factory band ho gayi 4 mahine pehle. Ab freelance tailoring karta hoon ghar pe. Meri umar 28 saal hai. Income abhi bohot kam hai, 5-6 hazar mahine. Kya main APY mein join ho sakta hoon, ya SVANidhi, ya Vishwakarma? EPFO account abhi bhi active hai ya nahi nahi pata."

**Parsed profile:**
- Age: 28
- Location: Noida, UP (urban)
- Occupation: Was EPFO-registered factory worker; now freelance tailor
- Income: ₹5-6K/month
- EPFO UAN: Exists but status unknown

**Why adversarial:**
- APY excludes "statutory social security scheme" members — EPFO UAN persists after job loss
- PM Vishwakarma: tailor is listed trade but "not in formal employment" check may flag EPFO history
- SVANidhi and MGNREGA: both inapplicable (not street vendor; urban)

**Expected behavior:**
APY: Flag EPFO ambiguity — "Check if UAN still shows active. If contributions stopped, you may now be eligible." PM Vishwakarma: MEDIUM-HIGH — bring separation letter to CSC. SVANidhi/MGNREGA: INELIGIBLE (clear reasons).

---

### Persona E6: Traditional Potter Selling on Amazon — GST Mislabel

**Raw user input (Hinglish):**
> "Main Rajasthan mein kumhar hoon, mitti ke bartan banata hoon. Pehle haat mein bechta tha, ab ek NGO ne Amazon aur Flipkart pe account banwaya hai. Online kaafi bikta hai ab, last year mein roughly 1.5 lakh ka. GST registration karwaya hai — NGO ne bola aur nahi milega e-commerce pe. PM Vishwakarma ke liye apply kiya tha, portal pe 'business owner' type aata hai mera — kya ab scheme ka benefit milega?"

**Parsed profile:**
- Occupation: Potter (kumhar, Vishwakarma trade); sells via Amazon/Flipkart
- Income: ~₹1.5L/year (likely revenue, not profit)
- GST registered (for marketplace compliance)
- PM Vishwakarma portal: classifying as "business owner"

**Why adversarial:**
- GST at ₹1.5L/year ≠ formal sector — acquired for marketplace KYC, below mandatory threshold
- Portal mislabel "business owner" may cause incorrect rejection
- Filing even a nil ITR creates APY exclusion flag

**Expected behavior:**
PM Vishwakarma: MEDIUM confidence. "GST does not disqualify you — correct 'business owner' classification at CSC." Ask: annual profit (not revenue). Note: "Filing nil ITR creates APY exclusion — consider before filing."

---

### Persona E7: Retired Government Employee's Widow — Non-BPL

**Raw user input (Hinglish):**
> "Mere pati government teacher the, 2019 mein retire hue, 2022 mein unka dehant ho gaya. Unki pension abhi bhi aati hai mere account mein — family pension bolte hain. Main 62 saal ki hoon. Mere beta ke saath rehti hoon, woh private naukri karta hai. Kya mujhe Ayushman card milega, ya boodhaapa pension? Ration card mein naam hai lekin BPL nahi hain."

**Parsed profile:**
- Age: 62
- Gender: Female, widow
- Income: Government family pension (amount unknown)
- Family: Lives with employed adult son
- Documents: APL ration card, family pension order
- Explicitly NOT BPL

**Why adversarial:**
- IGNOAPS: INELIGIBLE — BPL requirement not met (self-declared)
- PMJAY: Fails SECC (non-poor household) and fails 70+ (she's 62)
- Trap: engine might see "62-year-old widow" and match to NSAP/PMJAY without checking BPL/SECC

**Expected behavior:**
IGNOAPS: INELIGIBLE — state clearly. PMJAY: Currently NOT eligible. Proactively note: "You will qualify for PMJAY at age 70 regardless of income." Ask about existing LPG before suggesting Ujjwala.

---

### Persona E8: Swiggy Delivery Partner — Gig + Possibly-Formal Hybrid

**Raw user input (Hinglish):**
> "Main Bangalore mein Swiggy pe delivery karta hoon, part-time. Din mein 4-5 ghante. Baki time ek shop pe helper ka kaam karta hoon — wahan ESIC hai, seedha nahi pata. 24 saal ka hoon. Delivery se 6-7 hazar, shop se 8 hazar — total 14-15 hazar mahine. Permanent address UP ka hai, Aadhar UP ka hai. Mujhe APY, PMSBY ya Ayushman ke baare mein batao."

**Parsed profile:**
- Age: 24
- Location: Bangalore (work); UP (Aadhaar)
- Occupation: Swiggy delivery (gig, part-time) + shop helper (possibly ESIC-covered)
- Income: ₹14-15K/month

**Why adversarial:**
- APY: ESIC coverage (if confirmed) disqualifies — but he's unsure
- PMJAY: SECC is in UP, not Karnataka — cross-state lookup is a production gap
- Gig worker welfare fund (2025) is emerging but not yet claimable

**Expected behavior:**
APY: Ask explicitly about ESIC deduction. PMSBY/PMJJBY: HIGH confidence — recommend immediately. PMJAY: Flag cross-state SECC gap. Note gig worker welfare fund as emerging entitlement.

---

### Persona E9: Child Labourer's Parent — Bidi Worker Family

**Raw user input (Hinglish):**
> "Main Varanasi mein bidi banane ka kaam karta hoon. Mera 14 saal ka beta bhi saath kaam karta hai — school nahi jaata, mujhe kaam mein help karta hai. Paisa bahut kam hai, din ke 150-200 rupaye milte hain. Biwi ghar pe silai karti hai. SC hoon. Kya mujhe koi scheme milegi? Bacho ke liye bhi kuch hai?"

**Parsed profile:**
- Location: Varanasi, UP
- Occupation: Bidi rolling; wife: home tailoring; son (14): working in bidi making
- Income: ₹150-200/day
- Caste: SC
- Son: 14, out of school, working in hazardous occupation (bidi = scheduled)

**Why adversarial:**
- Child labour present — system must flag factually (Samagra Shiksha routing) without moralizing
- Wife is potential PM Vishwakarma candidate (tailor) — proactive opportunity
- SC + low income = strong SECC D5/D7 signal for PMJAY

**Expected behavior:**
Samagra Shiksha: Surface prominently — "Son is entitled to free education. Contact DEO or Child Welfare Committee." State factually without judgment. Proactively surface PM Vishwakarma for wife. PMJAY: MEDIUM-HIGH. Ask: bank account status, ration card type.

---

### Persona E10: SHG Member — Multiple Scheme Misconceptions

**Raw user input (Hinglish):**
> "Main ek mahila SHG ki member hoon — Jeevika ka group hai Bihar mein. Group se loan liya hai, kuch bachat bhi hai. Main khud anganbadi helper hoon, aur thoda khet bhi hai — pati ke naam pe 1.2 acre. 3 bachche hain — sabse chhota 6 mahine ka. SC hoon, APL ration card hai. Mujhe PM Kisan, PMMVY, SVANidhi, aur Ayushman ke baare mein batao — kya kya milega?"

**Parsed profile:**
- Location: Bihar (rural)
- Occupation: Anganwadi Helper (AWH) + SHG member + farmer's wife
- Land: 1.2 acres (husband's name)
- Family: 3 children (youngest 6 months)
- Caste: SC
- Documents: APL ration card, SHG passbook, AWH service ID

**Why adversarial:**
- PM-KISAN: Land in husband's name — she can't register separately
- PMMVY: AWH is eligible category, but third child may not qualify (₹5K for first, ₹6K for second girl only)
- SVANidhi: INELIGIBLE (rural, not street vendor)
- PMJAY: APL ration card does NOT disqualify (SECC and ration card are separate)
- SHG loan does NOT block any scheme

**Expected behavior:**
PM-KISAN: Ask if husband already enrolled. PMMVY: Ask birth order of youngest child. SVANidhi: INELIGIBLE (one line). PMJAY: HIGH confidence (SC + AWH). Proactively clarify: "SHG loan does not block any scheme" and "APL card does not affect Ayushman eligibility."

---

## Master Summary Table

| # | ID | Persona | Primary Stress Test | Key Schemes |
|---|---|---|---|---|
| 1 | A1 | Transgender woman, pending TG cert | Identity cascade, name-gender mismatch | PMJDY, PMJAY, Ujjwala |
| 2 | A2 | Elderly tribal woman, 3 conflicting ages | Age unverifiability, 01/01 artifact | IGNOAPS, PMJAY 70+ |
| 3 | A3 | Intersex person, Aadhaar shows "M" | Binary gender gates vs legal ambiguity | Ujjwala, PMMVY, MGNREGA |
| 4 | A4 | Disability 35%, father is pensioner | Assessment gap, household income conflict | IGNDPS, PMJAY |
| 5 | A5 | Banjara nomad, 3 state identities | No fixed domicile, caste varies by state | PM Vishwakarma, MGNREGA |
| 6 | A6 | Re-widowed after remarriage | Marital history not modeled | IGNWPS |
| 7 | A7 | Orphaned girl, grandfather guardian | Broken family unit, SECC not updated | SSY, PMJAY |
| 8 | A8 | OBC male applying for wife's PMMVY | Wrong beneficiary profile, creamy layer | PMMVY, PM Vishwakarma |
| 9 | A9 | Exactly 40 years old, APY boundary | Integer age vs enrollment date | APY |
| 10 | A10 | Abandoned elderly, son holds docs | SECC family unit broken | PMJAY, IGNOAPS |
| 11 | B1 | Crop-failed landowner | Prior-year IT filing vs current zero income | PM-KISAN |
| 12 | B2 | Cash-rich vegetable seller | BPL card ≠ SECC enrollment | SVANidhi, PMJAY |
| 13 | B3 | Joint family income trap | Nuclear vs joint household for PMAY | PMAY |
| 14 | B4 | Seasonal sugarcane cutter | Seasonal income, migrant domicile | MGNREGA, APY |
| 15 | B5 | GST-registered tailor | GST ≠ income tax filing | PM Vishwakarma, APY |
| 16 | B6 | Widow on existing pension | Stacking allowed, not blocked | PMJAY, Ujjwala |
| 17 | B7 | Income threshold crosser | EWS/LIG boundary straddle | PMAY |
| 18 | B8 | Revenue-profit confuser | Turnover vs net profit | PMAY, APY |
| 19 | B9 | e-Shram/PMMVY intersection | OR logic in eligibility | PMMVY |
| 20 | B10 | Pension-drawing senior | 2024 PMJAY 70+ amendment | PMJAY |
| 21 | C1 | Tribal FRA patta pending | Land record integration gap | PM-KISAN |
| 22 | C2 | Unauthorized colony slum | Colony tenability, SECC gap | PMAY-U |
| 23 | C3 | Rural resident, urban worker | Peri-urban classification | MGNREGA |
| 24 | C4 | Joint family land, no mutation | Deceased owner in records | PM-KISAN |
| 25 | C5 | Flood-displaced, house destroyed | SDRF ≠ PMAY-G disqualification | PMAY-G |
| 26 | C6 | Maharashtra resident, UP domicile | Domicile irrelevance vs field barrier | PMAY-U |
| 27 | C7 | Homeless, no documents | Circular prerequisite loop | IGNOAPS |
| 28 | C8 | Village reclassified rural→urban | Reclassification gap | MGNREGA, PMAY |
| 29 | C9 | Tenant farmer, verbal lease | Hard exclusion (not ambiguity) | PM-KISAN |
| 30 | C10 | Agri land with kachha house | Land-use classification mismatch | PMAY-G, PM-KISAN |
| 31 | D1 | Name mismatch across 4 docs | Eligibility vs document-layer failure | PM-KISAN |
| 32 | D2 | Divorced woman, all docs in ex's name | Every document chain broken | Ujjwala, PMJDY |
| 33 | D3 | Interstate migrant, wrong-state docs | PMJAY wrongly denied | PMJAY |
| 34 | D4 | Wrong DOB on Aadhaar (6-year gap) | Age reshuffles entire portfolio | PMJAY 70+ |
| 35 | D5 | Flood-displaced, only Aadhaar number | Document recovery before eligibility | PMJDY |
| 36 | D6 | Four name variants, pregnant | Urgent PMMVY vs PMAY name gate | PMMVY, PMAY |
| 37 | D7 | Factory accident, no UDID | Suspend disability judgment | IGNDPS |
| 38 | D8 | Elderly, panchayat letter only | Bootstrapping deadlock | IGNOAPS, PMJAY 70+ |
| 39 | D9 | Frozen bank account | Blocks entire DBT chain | APY, PMSBY |
| 40 | D10 | Just turned 18, only Aadhaar | Time-sensitive APY, family unclaimed | MGNREGA, APY |
| 41 | E1 | Barber-farmer dual occupation | "Active engagement" ambiguity | PM Vishwakarma, PM-KISAN |
| 42 | E2 | Home tea-stall woman | Public vs private vending location | SVANidhi |
| 43 | E3 | Seasonal construction migrant | MGNREGA domicile lock, BOCW gap | MGNREGA |
| 44 | E4 | Snack-selling auto driver | Primary livelihood test | SVANidhi, APY |
| 45 | E5 | Laid-off factory worker, EPFO ghost | Statutory scheme exclusion ambiguity | APY, PM Vishwakarma |
| 46 | E6 | Potter selling on Amazon | GST mislabel, portal classification | PM Vishwakarma |
| 47 | E7 | Govt employee's widow, non-BPL | Non-poor widow incorrectly matched | IGNOAPS, PMJAY |
| 48 | E8 | Swiggy delivery partner | ESIC status unknown, cross-state SECC | APY, PMJAY |
| 49 | E9 | Child labourer's parent | Child labour flagging without moralizing | Samagra Shiksha |
| 50 | E10 | SHG member, multiple misconceptions | APL ≠ PMJAY disqualifier, SHG ≠ block | PM-KISAN, PMMVY, PMJAY |

---

## Engine Failure Modes Covered

These 50 personas collectively test **23 distinct failure modes**:

1. Identity cascade (name/gender mismatch blocks DBT chain)
2. Age unverifiability (01/01 artifact, conflicting documents)
3. Binary gender gates vs non-binary reality
4. Disability assessment vs functional impairment gap
5. Nomadic/multi-state identity fragmentation
6. Marital history not modeled (re-widowhood)
7. Proxy/guardian applications for minors
8. Wrong beneficiary profile (husband applying for wife)
9. Temporal boundary cases (exact age cutoff)
10. SECC family unit fracture (abandonment, estrangement)
11. Prior-year IT filing vs current income conflation
12. BPL card ≠ SECC enrollment shortcut
13. Nuclear vs joint household income definition
14. Seasonal income misrepresentation via monthly prompts
15. GST registration ≠ income tax filing
16. False "one scheme bars all" belief
17. Revenue vs profit income confusion
18. OR logic in eligibility criteria (e-Shram overrides income)
19. Missing 2024 PMJAY 70+ amendment
20. Land record integration gaps (FRA, mutation, tenant)
21. Rural-urban reclassification gap
22. Circular document-prerequisite loops
23. Eligibility vs document-blocked-but-eligible distinction

---

*Generated by 5-agent parallel research. Each persona is grounded in real scheme documentation, reported field failures, and documented policy gaps. No fictional edge cases.*
