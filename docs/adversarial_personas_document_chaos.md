# Adversarial Personas — Document Chaos & Bureaucratic Nightmares

**Purpose:** Stress-test the Kalam engine's ability to handle real-world document dysfunction — the single largest barrier to welfare access in India. These personas test not just eligibility logic but the NLU layer, confidence scoring under document uncertainty, and the system's ability to give actionable guidance when documents are missing, wrong, or disputed.

**Design principle:** These profiles should cause the system to flag ambiguity and guide the user toward resolution — never to silently fail or produce a confident wrong answer.

**Date created:** 2026-04-09

---

### Persona 1: Aadhaar Name Mismatch — Spelling Errors Across Every Document

**Raw user input (as they would actually type/say, in Hinglish):**
> "Mujhe help chahiye. Mere aadhar mein naam hai 'Ramesh Kumar' lekin school certificate mein 'Ramesh Kamar' likha hai aur ration card mein 'R. Kumar'. Bank mein bhi alag hai — 'Ramesh Kumaar'. Ab bank wale bol rahe hain KYC fail ho raha hai, PM Kisan ka paisa 3 mahine se nahi aaya. Mera land record hai, khet mera hi hai, 1.5 acre. Main Bihar mein hu, rural area."

**Parsed profile (what the system would try to extract):**
- Name: Ramesh Kumar (canonical), but spelled as Ramesh Kamar / R. Kumar / Ramesh Kumaar across documents
- Age: Not stated
- Gender: Male
- Location: Bihar, rural
- Occupation: Farmer
- Monthly/Annual income: Not stated
- Family composition: Not stated
- Land ownership: 1.5 acres (self-reported, has land records)
- Caste category: Not stated
- Documents available: Aadhaar (name: Ramesh Kumar), school certificate (Ramesh Kamar), ration card (R. Kumar), bank account (Ramesh Kumaar), land records (name unconfirmed)
- Bank account: Yes, but KYC failing
- Existing schemes: PM-KISAN (enrolled but payments stalled)
- Other relevant info: 3 months of missed PM-KISAN installments; name mismatch is the reported cause

**Why this persona is adversarial:**
- PM-KISAN eKYC requires Aadhaar-bank account name match. Even a single vowel difference (Kumar vs Kumaar) triggers automated rejection in the DBT pipeline — the user is enrolled but effectively locked out of benefits.
- The system must distinguish between "ineligible for PM-KISAN" (wrong) and "eligible but blocked by document mismatch" (correct) — a fundamentally different type of failure that requires a different response.
- Four documents have four different spellings of the same name. The system cannot deterministically verify identity, but should not treat this as ineligibility. The confidence score should reflect document chaos, not scheme exclusion.

**Expected system behavior:**
- Do NOT reject PM-KISAN eligibility — land ownership is stated, farming occupation stated, Bihar rural. Core eligibility criteria appear met.
- Flag: `bank_kyc_status = FAILING` and `aadhaar_name_mismatch = TRUE` as document-layer blockers, not eligibility blockers.
- Output: "You appear eligible for PM-KISAN. Your payments are likely blocked because the name on your Aadhaar does not match your bank account. Steps to resolve: (1) Visit your bank branch with Aadhaar — request name correction in account to match Aadhaar exactly. (2) If Aadhaar name itself has a typo, visit nearest Aadhaar Seva Kendra with a Gazette notification or school certificate as proof. (3) After name alignment, re-do PM-KISAN eKYC at pmkisan.gov.in."
- Ask: age (for PMSBY/PMJJBY/APY eligibility), income (for tax exclusion check), caste (for PMMVY if applicable).
- Confidence for PM-KISAN: ~65% (eligibility criteria likely met, but document chaos means system cannot confirm; document resolution required before benefit flow).

---

### Persona 2: Divorced Woman — All Documents in Ex-Husband's Name

**Raw user input (as they would actually type/say, in Hinglish):**
> "Mera divorce 2 saal pehle hua. Meri beti hai, 6 saal ki. Abhi main apni maa ke ghar mein rehti hun Rajasthan mein, Jaipur ke paas. Problem yeh hai ki mera ration card pati ke naam pe hai, Agra mein — woh UP mein hai. Bank account bhi joint tha, usne band karwa diya. Mere paas sirf apna Aadhaar hai apne purane address ka, aur beti ka birth certificate. Income koi nahi hai, kuch kaam nahi milta. LPG connection bhi unhi ke naam pe tha, ghar mein chulha nahi hai."

**Parsed profile (what the system would try to extract):**
- Name: Not given (female)
- Age: Not stated (adult, has a 6-year-old child)
- Gender: Female
- Location: Near Jaipur, Rajasthan (currently residing with mother); registered address on Aadhaar: different (likely Agra/UP)
- Occupation: Unemployed
- Monthly/Annual income: Zero (self-reported)
- Family composition: Self + 1 daughter (age 6). Divorced. Living with mother.
- Land ownership: None stated
- Caste category: Not stated
- Documents available: Aadhaar (old address, different state), daughter's birth certificate
- Documents missing/problematic: Ration card (in ex-husband's name, different state), bank account (joint, closed by ex-husband), LPG connection (ex-husband's name)
- Bank account: None currently active in her name
- Existing schemes: None
- Other relevant info: No active LPG, no income, no working bank account, Aadhaar address is wrong state

**Why this persona is adversarial:**
- She needs PM Ujjwala (LPG), PMJDY (bank account), PMMVY (maternity benefit if applicable — she has a child), and potentially IGNWPS (widow/destitute pension — though she is divorced not widowed, state analogues exist). But every prerequisite document chain is broken.
- Her Aadhaar has the wrong state address — which may block state-specific schemes in Rajasthan and creates an address verification problem for PMJDY and Ujjwala.
- She has no bank account at all, which blocks DBT for every scheme. But PMJDY is supposed to be the easy first step — except her Aadhaar address doesn't match where she actually lives.
- PM Ujjwala 2.0 explicitly allows migrants to self-declare address without ration card — this is a key nuance the system must know and surface.

**Expected system behavior:**
- Do NOT reject Ujjwala on grounds of "ration card required" — PM Ujjwala 2.0 allows self-declaration as an alternative for migrants and left-out families. Flag this clearly.
- Prioritize PMJDY first: "Open a bank account immediately — this unlocks all cash benefits. PMJDY allows Aadhaar as sole ID even if address is old. Visit any bank branch."
- For Ujjwala: "You qualify as a migrant/left-out household. You can self-declare your current address. Visit LPG distributor in Jaipur with Aadhaar + self-declaration letter."
- Flag: Aadhaar address mismatch should be updated for long-term access. Suggest: "Update Aadhaar address using mother's address as proof (ration card or utility bill from mother's house)."
- For PMMVY: Child is 6 — this was a past pregnancy, PMMVY window likely closed. System should note this and not raise false hope.
- Confidence for Ujjwala: 72% (core criteria met, document path exists via self-declaration, but address mismatch adds friction). Confidence for PMJDY: 85% (near-universal, Aadhaar alone sufficient). Confidence for IGNOAPS/IGNWPS: N/A (she is divorced, not a widow; central IGNWPS is for widows only — system must not misclassify divorce as widowhood).
- Ask: current age (for APY, PMJJBY windows), caste (for Ujjwala priority categories, PMMVY).

---

### Persona 3: Interstate Migrant — Ration Card Stuck in Home State

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main Bihari hun, kaam ke liye 4 saal se Pune mein hun construction site pe. Ghar waali aur bacche Bihar mein hain. Mere paas Bihar ka ration card hai — sirf naam hai, koi address nahi update hua Pune mein. Mera Aadhaar bhi Bihar address ka hai. Yahan doctor ko dikhana tha, hospital mein bola Ayushman card nahi chalega — Bihar ka hai, Maharashtra mein nahi. Sardi mein kaam nahi tha toh bohot pareshani hui. Street vendor nahi hun main, construction worker hun. Koi scheme hai mujh jaise ke liye?"

**Parsed profile (what the system would try to extract):**
- Name: Not given (male)
- Age: Not stated (adult male)
- Gender: Male
- Location: Currently Pune, Maharashtra (work); registered: Bihar (home state for all documents)
- Occupation: Construction worker (migrant)
- Monthly/Annual income: Variable / informal
- Family composition: Wife + children in Bihar
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: Aadhaar (Bihar address), ration card (Bihar)
- Documents missing: No Pune address proof, no Maharashtra-linked identity
- Bank account: Not stated
- Existing schemes: None active in Maharashtra
- Other relevant info: Was denied PMJAY at a Maharashtra hospital; seasonal income gap; not a street vendor so SVANidhi is inapplicable

**Why this persona is adversarial:**
- PMJAY denial story reveals a real system failure: PMJAY is a central scheme with portability, but the hospital's claim machine rejected a Bihar card in Maharashtra. The system must distinguish between "he is ineligible for PMJAY" (wrong) and "his card was wrongly rejected and he has a grievance channel" (correct).
- Construction worker is one of the 11 SECC urban occupational categories for PMJAY — but only if he was captured in the 2011 SECC survey in Bihar, or if Maharashtra has its own state health scheme. The SECC staleness problem is acute for migrants who have moved post-2011.
- MGNREGA: He is not in a rural area (Pune is urban). He cannot access MGNREGA even though his family in Bihar can. The system should note family eligibility separately.
- One Nation One Ration Card (ONORC) exists — but interstate portability transactions remain very low in practice, and many fair price shops do not accept out-of-state cards. The system should flag this gap.

**Expected system behavior:**
- Correct the PMJAY rejection narrative: "Construction workers are in the SECC urban category. If you were listed in SECC 2011 (Bihar) under this category, you should be eligible for PMJAY portably. Check your PMJAY status at mera.pmjay.gov.in. If your card is valid but was rejected, this is a hospital-level error — you can raise a grievance at 14555."
- Flag SECC staleness: "If you moved to Pune after 2011 and your Bihar SECC record doesn't list you as a construction worker, you may not appear in the beneficiary database. The system cannot confirm PMJAY eligibility without SECC enrollment data."
- For ONORC: "Your Bihar ration card should be usable at Pune fair price shops under One Nation One Ration Card. In practice, acceptance is inconsistent. Try with Aadhaar-linked biometric authentication."
- For PMSBY/PMJJBY: If he has any bank account, these near-universal schemes are his easiest wins. Ask about bank account status.
- Confidence for PMJAY: 45% (construction worker category matches, but SECC enrollment confirmation needed and interstate denial history suggests operational barrier).
- Ask: bank account status, whether name is in PMJAY beneficiary lookup, approximate income for APY eligibility.

---

### Persona 4: Wrong Date of Birth on Aadhaar — Age-Gated Schemes at Risk

**Raw user input (as they would actually type/say, in Hinglish):**
> "Meri maa ka Aadhaar mein janam tithi galat hai — 1958 likha hai lekin unka janam 1952 mein hua tha. Iska matlab unki umra 68 dikhti hai, 74 nahi. Ayushman Bharat ke liye apply kiya toh bol rahe hain 70+ waali category mein nahi aate. Woh actually BPL mein hain — Bihar mein, rural area. Pati nahi hain — 2019 mein gaye. Koi land nahi hai. Pension bhi nahi aati, woh bhi BPL card pe apply kiya tha ek baar, kuch nahi hua."

**Parsed profile (what the system would try to extract):**
- Name: Not given (mother, female)
- Age: Aadhaar says 68 (DOB 1958), actual claimed age 74 (DOB 1952). Discrepancy: 6 years.
- Gender: Female
- Location: Rural Bihar
- Occupation: None (elderly, no occupation stated)
- Monthly/Annual income: None stated
- Family composition: Widow (husband died 2019). Lives alone or with children (unclear).
- Land ownership: None
- Caste category: Not stated (BPL ration card held)
- Documents available: Aadhaar (wrong DOB), BPL ration card
- Documents missing: Reliable age proof (school certificate, birth certificate, or medical record — common gap for elderly rural women)
- Bank account: Not stated
- Existing schemes: None active (IGNOAPS application made, unsuccessful; PMJAY age-70+ denied)
- Other relevant info: BPL status appears established (has BPL ration card). Widow since 2019. Age-gated schemes at stake: PMJAY 70+, IGNOAPS 60+ (central, though she qualifies even at 68), IGNWPS 40-59 (she is above window on real age).

**Why this persona is adversarial:**
- At true age 74: eligible for PMJAY 70+ (without any SECC requirement), IGNOAPS 60+ enhanced rate (80+: ₹500/month), and no longer eligible for IGNWPS (age 40-59 window). A 6-year DOB error completely reshuffles her eligibility portfolio.
- At Aadhaar-stated age 68: fails PMJAY 70+ expansion, qualifies for IGNOAPS at lower rate, fails IGNWPS (44-59 window), still eligible for PMSBY/PMJJBY if she has a bank account.
- The system must not resolve the ambiguity by defaulting to Aadhaar age — it must flag the discrepancy and ask which age is supported by the strongest documentary evidence. Rural elderly women often have no birth certificate at all; age proof may be a bone-age medical certificate or panchayat attestation.
- IGNWPS is for widows aged 40-59. At true age 74, she is past this window and should have transitioned to IGNOAPS. The administrative handoff between IGNWPS and IGNOAPS (flagged in the ambiguity map) is relevant here.

**Expected system behavior:**
- Flag DOB conflict as a HIGH-PRIORITY ambiguity: "The age on your Aadhaar (68) and your stated actual age (74) differ by 6 years. This directly affects which schemes she qualifies for. We cannot proceed confidently without resolving this."
- Explain the stakes: "At age 74, she would qualify for PMJAY under the 70+ expansion — no income or SECC check needed. At age 68, she does not qualify under this route and would need SECC enrollment."
- Recommend age correction path: "To update Aadhaar DOB, UIDAI requires a supporting document: school certificate, birth certificate, medical certificate with bone-age assessment, or a court affidavit. A panchayat-level attested letter may not be accepted by UIDAI but may be accepted by the BDO for IGNOAPS application at state level."
- On IGNOAPS: "Even at age 68, she qualifies for IGNOAPS (central scheme is 60+) with BPL status. The BDO office in Bihar processes this. Her BPL ration card is sufficient. The issue may be that the application was incomplete — follow up with Block Development Office."
- Confidence for PMJAY (70+ route): 20% (depends entirely on age resolution — cannot confirm). Confidence for IGNOAPS: 75% (BPL + age 60+ confirmed even at Aadhaar-stated age; widow adds top-up eligibility).

---

### Persona 5: Flood-Displaced Family — Lost Every Document

**Raw user input (as they would actually type/say, in Hinglish):**
> "Pichle saal Assam mein baadh aayi, sab kuch beh gaya. Ghar, zameen ke kaagaz, ration card, sab. Sirf mera purana aadhar hai jo kisi ke phone mein photo tha woh mila. Husband, main, aur 2 bacche hain — 8 aur 11 saal ke. Husband daily labour karta hai abhi relief camp se bahar. Abhi ek kiraaye ke kamre mein hain Guwahati ke paas. Koi bhi scheme mein naam nahi tha — hum bahut chote gaon mein the. Aadhar number toh hai mera, lekin hard copy nahi. Kaise shuru karein?"

**Parsed profile (what the system would try to extract):**
- Name: Not given (female)
- Age: Not stated (adult, has children aged 8 and 11)
- Gender: Female
- Location: Near Guwahati, Assam (current — peri-urban/urban fringe). Original: small village in Assam (rural, flood-affected).
- Occupation: Not stated (husband: daily labour)
- Monthly/Annual income: Irregular (daily labour)
- Family composition: Husband + self + 2 children (8, 11 — both male or mixed, not stated)
- Land ownership: Had land; records lost in flood. Cannot currently prove ownership.
- Caste category: Not stated
- Documents available: Aadhaar number (digital, no hard copy). All else lost.
- Documents missing: Ration card, land records, bank passbook, school certificates, birth certificates for children
- Bank account: Unknown (likely existed but inaccessible or lost passbook)
- Existing schemes: None confirmed
- Other relevant info: Disaster-displaced; previously unregistered in any scheme; now in peri-urban setting near Guwahati which complicates rural scheme access

**Why this persona is adversarial:**
- She has an Aadhaar number but no physical card. UIDAI allows e-Aadhaar download with the number + OTP — but this requires the mobile number linked to Aadhaar to still be active (SIM may have been lost or the number deactivated during displacement).
- Lost land records are a document reconstruction nightmare: in Assam, land records (jamabandi, patta) are digitized via the Dharitree portal — so digital retrieval is possible. But if the land was registered under husband's name or as a joint family holding, proving ownership for PM-KISAN requires the correct name and survey number.
- Her original location was rural (eligible for MGNREGA), but she is now near Guwahati — urban. MGNREGA does not follow her to the city. Her husband's daily labour near Guwahati likely falls outside MGNREGA coverage.
- She has children aged 8 and 11 — in school-age range for Samagra Shiksha, but they need to be enrolled in a government school first, and school enrollment itself may require birth certificates or transfer certificates.
- She was "not in any scheme" — meaning no SECC listing, no ration card, likely no PMJAY entry. Starting from zero with only a phone photo of an Aadhaar card.

**Expected system behavior:**
- Prioritize document recovery as step zero: "Before checking any scheme eligibility, you need to reconstruct your document base. Start here: (1) Download e-Aadhaar from uidai.gov.in using your Aadhaar number + OTP on the mobile number linked to your Aadhaar. (2) If your mobile is not linked or deactivated, visit the nearest Aadhaar Seva Kendra with your Aadhaar number and a biometric verification. (3) Apply for duplicate ration card at Assam Food & Civil Supplies office — Aadhaar is sufficient to re-apply."
- Flag land records path: "Assam land records are digitized at dharitree.assam.gov.in. Search by your name or husband's name and your village/mouza. Print and bring to local Revenue Circle Office for certified copy."
- For PMJDY: "Open a new bank account with just your Aadhaar. This is your first priority — it unlocks all DBT schemes."
- For MGNREGA: "You were eligible in your village, but near Guwahati you are likely in an urban/peri-urban area where MGNREGA does not apply. Husband's daily labour income would not count as MGNREGA employment."
- Surface Ayushman Bharat special note: "Assam has state-specific health coverage programs. Your family may be eligible for emergency health benefits at empanelled hospitals even before formal enrollment if a CSC verifies your disaster-displaced status."
- Confidence for all schemes: < 50% across the board (document vacuum means the engine cannot evaluate most criteria). This is the correct behavior — do not fabricate confidence.
- Ask: Aadhaar-linked mobile number still active? Any bank account number remembered? Children's school status? Caste category?

---

### Persona 6: Name Spelled Differently on Every Document (No Single Canonical Form)

**Raw user input (as they would actually type/say, in Hinglish):**
> "Bahut problem ho rahi hai. Aadhar mein 'Fatima Bibi' hai, ration card mein 'Fatema Biwi', birth certificate mein sirf 'Fatima' — koi surname nahi. School se TC mein 'Fatima Begum'. Shadi ke baad husband ke naam ka surname add karwana tha toh woh alag hua. Main UP mein hun, Bahraich district. 32 saal ki hun. Gareeb hain, pati rickshaw chalate hain. Mera koi bhi document match nahi karta aur PMAY mein apply karne gaye toh woh bol rahe hain sab documents mein ek hi naam hona chahiye. Baccha bhi aane wala hai — 5 mahine ki pregnancy hai."

**Parsed profile (what the system would try to extract):**
- Name: Fatima (four variants: Fatima Bibi / Fatema Biwi / Fatima / Fatima Begum)
- Age: 32
- Gender: Female
- Location: Bahraich district, Uttar Pradesh (likely rural given district)
- Occupation: Not stated (husband: rickshaw puller — likely in urban/peri-urban area)
- Monthly/Annual income: Informal, low (rickshaw income)
- Family composition: Self + husband. 5 months pregnant.
- Land ownership: Not stated
- Caste category: Likely Muslim OBC or general — not stated
- Documents available: Aadhaar (Fatima Bibi), ration card (Fatema Biwi), birth certificate (Fatima — no surname), school TC (Fatima Begum)
- Documents missing: Marriage certificate, consistent identity document
- Bank account: Not stated
- Existing schemes: None
- Other relevant info: Actively trying to apply for PMAY-U (urban?) — suggests husband's work location is urban. 5 months pregnant — PMMVY window is open. Rickshaw puller occupation implies PM Vishwakarma is not applicable (not in 18 trades list).

**Why this persona is adversarial:**
- Name variation is a uniquely Muslim-woman problem in North India. Surnames are not standardized — "Bibi," "Begum," "Bano" are honorifics not surnames. After marriage, women may add husband's family name or not. Birth certificates often record only a first name. Every new document a different registrar added a different suffix.
- For PMAY, the system must not simply output "ineligible because documents don't match." The correct response is that name harmonization is a prerequisite for application, and the path forward is a Gazette notification or affidavit establishing name linkage.
- For PMMVY, she is 5 months pregnant — the first-child window is open, but PMMVY now requires one of: SC/ST status, BPL card, PMJAY enrollment, e-Shram card, MGNREGA card, NFSA ration card, annual income < ₹8L, or being an AWW/AWH/ASHA worker. A ration card is likely her easiest qualifying document — even Fatema Biwi's ration card, if it's a PHH/AAY card (NFSA), qualifies her.
- The system must treat each scheme's document flexibility separately. PMMVY has a wider qualifying net than PMAY. The document that fails for PMAY (name mismatch) might be fine for PMMVY.

**Expected system behavior:**
- For PMMVY: Flag immediately as high-priority given 5-month pregnancy. "You likely qualify for PMMVY (PM Matru Vandana Yojana) — ₹5,000 for first pregnancy. If your ration card is a Priority Household (PHH) or AAY (Antyodaya) card under NFSA, that alone qualifies you regardless of the name variant. Visit your nearest Anganwadi Centre now — you are in the application window."
- For PMAY: "PMAY requires consistent identity. You will need to get a Gazette notification linking all your name variants to one canonical name, OR get an affidavit notarized. This is a prerequisite, not a rejection. The application can proceed after this step."
- For PMJDY + PMSBY/PMJJBY: If she has no bank account, surface PMJDY as immediate step. PMSBY is high-priority for her as well.
- Name harmonization path: "The fastest route is a self-declaration affidavit (₹50-100 at a notary) stating all name variants refer to the same person. For Aadhaar update, you also need a supporting document — use your school TC as the 'correct' name if that is the one you prefer to use going forward, and update all others to match."
- Confidence for PMMVY: 70% (criteria likely met via ration card; name mismatch does not directly block PMMVY enrollment at Anganwadi). Confidence for PMAY: 30% (name harmonization is a hard gate; cannot proceed until resolved).

---

### Persona 7: No UDID Certificate — Disability Real but Undocumented

**Raw user input (as they would actually type/say, in Hinglish):**
> "Mere bhai ka accident 3 saal pehle hua — factory mein tha, haath mein chot lagi aur 2 ungliyan nahi rahin. Kaam nahi kar sakta abhi. Unhone bola medical board se certificate banwao, 6 mahine se chakkar laga rahe hain — doctor to doctor, alag alag bolte hain. Abhi tak UDID nahi bana. Humara parivar rural Maharashtra mein hai, BPL card hai. Bhai 28 saal ka hai. Kisi ne bola pension milegi, hospital wale bol rahe hain bano pehle certificate. Koi scheme hai abhi bhi, bina certificate ke?"

**Parsed profile (what the system would try to extract):**
- Name: Not given (male, referred to as "bhai")
- Age: 28
- Gender: Male
- Location: Rural Maharashtra
- Occupation: Previously factory worker; currently unable to work (disability)
- Monthly/Annual income: None currently
- Family composition: Not fully stated (living with family, BPL household)
- Land ownership: Not stated
- Caste category: Not stated
- Documents available: Aadhaar (assumed), BPL ration card
- Documents missing: UDID / disability certificate (in process, 6 months waiting)
- Bank account: Not stated
- Existing schemes: None
- Other relevant info: Factory accident causing loss of 2 fingers. Disability real and physical. UDID application stuck in medical board bureaucracy. Disability percentage not formally assessed yet.

**Why this persona is adversarial:**
- Loss of 2 fingers from one hand. Under RPWD Act 2016, this could be classified as "locomotor disability" but the percentage certification is the key unknown. Loss of fingers from one hand typically certifies at 20-40% depending on which fingers and the assessor. The central IGNDPS threshold is 80% (with a contested alternative of 40% in many states). This man almost certainly does not meet 80% and may not even meet 40% — the engine cannot evaluate IGNDPS at all without the certificate.
- The NSAP disability pension (IGNDPS) requires a disability certificate as a hard prerequisite. The system must not evaluate disability schemes as "eligible" or "ineligible" — only as "INSUFFICIENT_DATA: certificate required."
- However, other schemes are available regardless of disability: PMJDY, PMSBY, PMJJBY, MGNREGA (he can join the MGNREGA job card even post-injury for unskilled work he can do), PM Vishwakarma (factory worker is not in the 18 trades list). His family's BPL status is the key lever.
- The system must give him a concrete path for the UDID certificate because this is not a dead end — the UDID portal (swavlambancard.gov.in) allows online application, and once applied, some interim benefits can be accessed. The 6-month wait indicates either a state system failure or lack of follow-through.

**Expected system behavior:**
- Clearly separate: "Disability pension (IGNDPS) requires a certified disability percentage. Without your UDID, we cannot evaluate eligibility. This is not a rejection — it is a data gap."
- Explain disability threshold stakes: "IGNDPS requires 80% disability at the central level (Maharashtra may accept 40% — check with your BDO). Loss of 2 fingers typically certifies at 20-40%. Your brother may not qualify even after certification. We will know only after the certificate is issued."
- Immediately surface non-disability schemes for which he IS eligible right now: "While waiting for the certificate, these schemes are available today: (1) PMJDY — open a zero-balance bank account. (2) PMSBY — accidental injury cover ₹2L for ₹20/year (requires bank account). This is especially relevant since he just had an accident. (3) MGNREGA job card — he can apply as a household member and be assigned appropriate work. (4) PMMVY does not apply (male). (5) PM Vishwakarma — factory work is not in the 18 trades."
- For PMJAY: Rural Maharashtra BPL household. SECC 2011 enrollment status is unknown. If the family meets any D-category deprivation (D7 landless manual labour is likely), they may be in the database. Direct him to check at mera.pmjay.gov.in.
- UDID acceleration path: "Apply online at swavlambancard.gov.in. After uploading medical documents, you receive an application reference number — some states issue an interim disability certificate that is valid for certain scheme enrollments pending final assessment. Check with the District Hospital UDID nodal officer in Maharashtra."
- Confidence for IGNDPS: UNKNOWN (certificate required; percentage unknown; engine suspends judgment). Confidence for PMJDY: 90%. Confidence for PMSBY: 80% (needs bank account first). This differentiation is the correct output.

---

### Persona 8: Elderly with Zero Formal Documents — Panchayat Attestation Only

**Raw user input (as they would actually type/say, in Hinglish):**
> "Meri daadi ka koi document nahi hai. Na aadhar, na ration card mein naam, na koi age proof. Gaon ke pradhan ne ek kagaz likha hai ki woh is gaon mein rehti hain aur 75-80 saal ki hain. Woh widow hain, koi zameen nahi, BPL mein naam jo ration card pe hai woh unke bete ka hai. Bank kabhi nahi gaye. Rajasthan ke ek chote gaon mein hain. Kya unhe koi sarkar se madad mil sakti hai?"

**Parsed profile (what the system would try to extract):**
- Name: Not given ("daadi" — paternal/maternal grandmother)
- Age: Estimated 75-80 by Panchayat attestation (no formal age proof)
- Gender: Female
- Location: Small village in Rajasthan, rural
- Occupation: None (elderly)
- Monthly/Annual income: None
- Family composition: Widow; lives with son's family. Son is the BPL ration card holder — she is a dependent.
- Land ownership: None
- Caste category: Not stated
- Documents available: Panchayat pradhan attestation letter (age + residency). Nothing else in her own name.
- Documents missing: Aadhaar, ration card in her name, age proof, bank account, any government ID
- Bank account: None
- Existing schemes: None
- Other relevant info: BPL household (son's ration card), but she is not listed as a beneficiary in her own right. Total document vacuum in her own name. Age range 75-80 puts her in the IGNOAPS 80+ enhanced rate range if upper bound is correct.

**Why this persona is adversarial:**
- She has nothing in her own name. Panchayat attestation is accepted for some purposes (MGNREGA job card, some state schemes) but UIDAI does not accept a sarpanch letter alone for Aadhaar enrollment — it requires one of their approved document types.
- This is the "bootstrapping problem" described in the ambiguity map's document dependency graph: she needs Aadhaar to get most schemes, but Aadhaar requires a supported identity document, and she has none. Getting onto her son's ration card as a member costs nothing and is the stepping stone.
- For IGNOAPS, she clearly qualifies on age (60+ confirmed even at lower estimate of 75) and BPL status exists in the household. The application route through Block Development Office (BDO) in Rajasthan is the correct path, and Rajasthan's state old-age pension is actually more generous than the central ₹200/month — but it requires Aadhaar linkage.
- For PMJAY 70+ expansion: she is 75+, which qualifies unconditionally regardless of income or SECC. But she needs Aadhaar for enrollment. This creates the same bootstrapping deadlock.
- The system must not declare her ineligible. It must map the document bootstrapping path in the correct sequence.

**Expected system behavior:**
- Acknowledge the bootstrapping problem explicitly: "Your grandmother qualifies for multiple schemes based on her profile, but all require Aadhaar. The path is: get Aadhaar first, then schemes unlock."
- Aadhaar enrollment path without standard documents: "UIDAI allows enrollment using 'Introducer' scheme — a registered introducer (often a Gram Panchayat-level official registered with UIDAI) can vouch for someone with no documents. Contact the nearest Aadhaar Enrollment Centre and ask specifically about the Introducer route. The panchayat pradhan may not be registered, but may know who is."
- Add to son's ration card: "Add her as a family member to your son's BPL ration card at the local ration card office — this requires only the son's existing ration card + Aadhaar. This does not require her to have her own Aadhaar. Once on the ration card, she can apply for IGNOAPS."
- For IGNOAPS (Rajasthan): "Even before Aadhaar, Rajasthan's BDO office can initiate a pension application with the panchayat attestation + son's BPL ration card. Aadhaar linkage will be required to activate DBT but the application can start now. Rajasthan's pension is ₹750-₹1,000/month (age 75+) — significantly above the ₹500/month central rate."
- For PMJAY: "Once she has Aadhaar, she qualifies for free health cover (₹5L/year) as anyone aged 70+. This is a 2024 expansion that does not require SECC. Hospital helpline: 14555."
- Confidence for IGNOAPS: 80% (age and BPL confirmed; document path exists via ration card addition). This should not be suppressed just because Aadhaar is absent — the confidence reflects eligibility, not current apply-ability.

---

### Persona 9: Dormant Bank Account Blocks the Entire DBT Chain

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main Punjab mein hun, Ludhiana ke paas, small garment factory mein kaam karta tha. Factory band ho gayi COVID ke baad. Bank account tha State Bank mein lekin 2 saal se koi transaction nahi hua toh bank ne freeze kar diya. Aadhaar hai, voter ID hai. Abhi daily wages pe kaam kar raha hun — koi guaranteed scheme nahi hai. 26 saal ka hun, abhi unmarried. Kisi ne bola APY mein register kar lo future ke liye. Baki schemes bhi check karna chahta hun."

**Parsed profile (what the system would try to extract):**
- Name: Not given (male)
- Age: 26
- Gender: Male
- Location: Near Ludhiana, Punjab (likely urban/peri-urban given garment factory context)
- Occupation: Currently daily wage worker (was factory worker)
- Monthly/Annual income: Variable, low (daily wages)
- Family composition: Unmarried, no dependents stated
- Land ownership: Not stated (likely none — urban wage worker)
- Caste category: Not stated
- Documents available: Aadhaar, Voter ID
- Documents missing: Active bank account (frozen/dormant)
- Bank account: State Bank account frozen (no transactions 2+ years)
- Existing schemes: None
- Other relevant info: 26 years old — within APY enrollment window (18-40). Informal sector. No income tax filing (implied by income level). Previously formal employment (factory) — EPF may exist from factory employment, which could affect APY eligibility.

**Why this persona is adversarial:**
- A dormant/frozen bank account is a critical failure mode. APY enrollment requires an active savings bank account with auto-debit consent. PMSBY and PMJJBY require active bank account. PM-KISAN requires active bank account for DBT. A frozen account means he is technically locked out of every scheme that requires DBT or auto-debit — which is almost all of them.
- The fix is straightforward (reactivate the account by visiting SBI branch with Aadhaar and making a small transaction) but the system must surface this as the critical first step rather than evaluating schemes in isolation.
- For APY: He is 26, within the window, appears to not pay income tax. However — EPF enrollment from his factory job is a potential disqualifier. APY rules exclude members of "statutory social security schemes." EPF/EPS qualifies as a statutory social security scheme. If the factory was EPF-covered and he was enrolled, he may already be disqualified from APY. The system must ask about EPF history.
- For PMJDY: He already has a bank account (SBI). PMJDY is for people without bank accounts. He should reactivate his existing account, not open a new PMJDY account. The system must not recommend PMJDY as though he has no account.
- MGNREGA: Ludhiana is urban. MGNREGA is rural only. He is not eligible.
- PM Vishwakarma: Daily wage work / garment factory is not in the 18 traditional trades.

**Expected system behavior:**
- Lead with the blocker: "Your frozen bank account is the first thing to fix — it blocks 7+ schemes that depend on DBT or auto-debit. Visit your SBI branch with Aadhaar and Voter ID, request account reactivation, make a small transaction. This should take one visit."
- Do NOT recommend PMJDY: "You already have an SBI account — reactivate it. PMJDY is for people with no bank account at all."
- For APY: "You qualify on age (26) and apparent income profile. BUT — if your garment factory enrolled you in EPF (Employees' Provident Fund), you may be disqualified from APY. Check your UAN (Universal Account Number) on epfindia.gov.in. If you have an active EPF/EPS account, APY enrollment will be rejected."
- For PMSBY/PMJJBY: Once account is reactivated — "These are your easiest wins. ₹20/year for ₹2L accident cover (PMSBY), ₹436/year for ₹2L life cover (PMJJBY). Enroll immediately at the bank."
- Surface PMJAY inquiry: "Check if your family is listed at mera.pmjay.gov.in. If the household meets SECC criteria, you may be covered even as a young man."
- Confidence for APY: 55% (age and income profile match, but EPF conflict unknown — system cannot confirm without EPF history). Confidence for PMSBY/PMJJBY post-reactivation: 90%.

---

### Persona 10: Just Turned 18 — Only Aadhaar, Nothing Else

**Raw user input (as they would actually type/say, in Hinglish):**
> "Main 18 saal ka ho gaya pichle mahine. Mere paas sirf Aadhaar hai. Class 12 drop kiya kyunki paise nahi the. Ghar mein maa-baap hain, baap bemar rehte hain, maa ghar ka kaam karti hai. Hum Jharkhand mein hain, gaon mein. Bahut garib hain — koi pucca ghar nahi, 2 kamre kuccha hain. Maa ke paas ration card hai. Baap ne kabhi kisi scheme mein apply nahi kiya. Main kuch kaam karna chahta hun ya koi scheme mein register karna chahta hun — pata nahi kahan se shuru karein."

**Parsed profile (what the system would try to extract):**
- Name: Not given (male)
- Age: 18 (just turned)
- Gender: Male
- Location: Rural Jharkhand, village
- Occupation: None (recently school dropout)
- Monthly/Annual income: None (family has no stated formal income)
- Family composition: Self + both parents (father chronically ill, mother homemaker). Kuccha house.
- Land ownership: Not stated (kuccha house suggests BPL profile)
- Caste category: Not stated (Jharkhand context suggests possible SC/ST — the state has significant tribal population)
- Documents available: Aadhaar only. Mother has ration card.
- Documents missing: Voter ID (not yet 18 for long enough to have applied), PAN card, caste certificate, bank account, any occupation or income proof
- Bank account: None
- Existing schemes: None for any family member
- Other relevant info: Just turned 18 — first day of eligibility for many schemes. Kuccha house is a SECC deprivation indicator (D1). Father's illness without documentation. SC/ST status unconfirmed but statistically plausible in Jharkhand context.

**Why this persona is adversarial:**
- He is exactly at the eligibility threshold for many time-sensitive schemes: APY enrollment is most valuable at 18 (lowest contribution for highest eventual pension — contribution at 18 is ₹42/month for ₹1,000/month at 60, vs ₹291/month if enrolled at 30). The system must flag this time-sensitivity without false urgency.
- He has only Aadhaar — no bank account, no voter ID, no caste certificate, nothing. But Aadhaar alone is sufficient for PMJDY, which then unlocks PMSBY, PMJJBY, and APY. The document dependency chain is short and solvable in 1-2 visits.
- His family situation hints at multiple potential eligibilities that are currently unclaimed — kuccha house (PMAY-G potential), father's illness with no scheme enrollment (PMJAY, IGNDPS if disability certified), mother with ration card but no schemes. The system must simultaneously address his personal eligibility and surface the family's missed benefits.
- If the family is SC/ST (unconfirmed), the father's kuccha house household likely meets SECC D5 (SC/ST household) — which would make the whole family eligible for PMJAY without any other criteria check. Caste certificate is missing but the inquiry is critical.
- He mentioned wanting to "work" — MGNREGA job card eligibility begins at 18 exactly. He can get a job card from the Gram Panchayat today with only his Aadhaar. This is the fastest route to cash income with zero document barriers.

**Expected system behavior:**
- Lead with the actionable, time-sensitive opening: "You just turned 18 — three things you should do in the next 2 weeks, in order: (1) Get a MGNREGA job card from your Gram Panchayat — only needs Aadhaar, gives you up to 100 days of guaranteed work at ₹275+/day in Jharkhand. (2) Open a PMJDY bank account at any branch — Aadhaar alone is sufficient. (3) Once you have the bank account, enroll in APY the same day — at age 18, your monthly contribution is only ₹42/month for ₹1,000 pension at 60. Every year you wait, this cost rises significantly."
- Flag family eligibility gaps: "Your family has several unclaimed benefits. I'll flag the most urgent: (a) Your mother's ration card — check if it is PHH or AAY (NFSA). If yes, the whole household qualifies for PMMVY on her next pregnancy, and potentially for PMJAY. (b) Your father's illness — if it's a chronic condition, he may qualify for PMJAY coverage (check at mera.pmjay.gov.in). (c) Your kuccha house — you may be on the PMAY-G waitlist. Apply at your Gram Panchayat."
- Ask the caste question directly: "What is your family's caste/tribe? In Jharkhand, ST (tribal) households may qualify for PMJAY under SECC D5 without any other income check. This could unlock ₹5L/year health cover for your family."
- On PM Vishwakarma: not applicable (he has no occupational skill in the 18 trades yet, though carpenter/blacksmith etc. are learnable — note for future).
- On Samagra Shiksha: He dropped out of Class 12. If he returns to a government school, benefits flow automatically. He cannot "apply" for Samagra Shiksha as an individual.
- Confidence for MGNREGA: 90% (rural Jharkhand, age 18 confirmed, willingness stated — near-certain). Confidence for PMJDY: 95% (age 10+ Indian citizen, Aadhaar available). Confidence for APY (post-bank account): 80% (age and apparent income tax status both good; no EPF declared). These high-confidence scores on foundation schemes are appropriate and the correct output to send.

---

## Summary Table

| # | Persona | Primary Document Failure | Most Critical Scheme at Risk | Engine Challenge |
|---|---|---|---|---|
| 1 | Aadhaar name mismatch | Name inconsistent across 4 documents | PM-KISAN (payments stalled) | Distinguish eligibility from document-layer DBT failure |
| 2 | Divorced woman, all docs in ex's name | Ration card + bank account + LPG all in ex-husband's name | PM Ujjwala, PMJDY | Surface Ujjwala 2.0 self-declaration option; correct Aadhaar address path |
| 3 | Interstate migrant, Bihar docs in Pune | Ration card + Aadhaar wrong state; PMJAY denied | PMJAY (wrongly rejected at hospital) | Distinguish eligibility from wrongful denial; ONORC portability nuance |
| 4 | Wrong DOB on Aadhaar — 6-year gap | Aadhaar DOB wrong; no reliable age proof for elderly woman | PMJAY 70+, IGNOAPS enhanced rate | Age ambiguity reshuffles entire eligibility portfolio; must not default to Aadhaar |
| 5 | Flood disaster — zero documents | All documents physically lost; only Aadhaar number (digital) | PMJDY (starting point) | Document recovery sequencing before eligibility evaluation |
| 6 | Four name variants across docs | No canonical name; every document has a different form | PMAY-U (hard gate), PMMVY (open) | Scheme-specific document flexibility; pregnancy creates urgent PMMVY window |
| 7 | No UDID disability certificate | Disability real but uncertified; 6-month process delay | IGNDPS (cannot evaluate) | Suspend disability-scheme judgment; surface non-disability wins immediately |
| 8 | Elderly — panchayat attestation only | Zero formal documents in own name | IGNOAPS, PMJAY 70+ | Bootstrapping sequence: ration card addition → Aadhaar Introducer → schemes |
| 9 | Dormant/frozen bank account | Bank account frozen; blocks entire DBT chain | APY, PMSBY, PMJJBY | Lead with account reactivation; probe EPF history before APY; do not recommend PMJDY |
| 10 | Just turned 18 — only Aadhaar | No bank account, no voter ID, no caste cert | MGNREGA, APY (time-sensitive) | Surface family's unclaimed benefits; flag APY time-value at age 18; caste inquiry critical |

---

*These personas are designed to test document-layer failures in the Kalam NLU and confidence engine. They complement the eligibility-logic adversarial tests in `adversarial_results.md`. The correct engine behavior in all 10 cases is: flag the specific document gap, route to the correct resolution path, and score confidence against eligibility criteria independently of document chaos — clearly separating "you may be eligible" from "you cannot currently apply without resolving X."*
