# Adversarial Personas: Land, Housing & Geographic Edge Cases

**Purpose:** 10 brutally realistic personas stress-testing the Kalam engine on the messiest category of Indian welfare — land tenure, housing status, and geographic classification.
**Designed for:** Evaluator live-testing. Each persona should force the engine to surface ambiguity rather than fabricate confidence.
**Generated:** 2026-04-09

---

### Persona 1: Tribal Forest Dweller with Pending FRA Patta

**Raw user input (as they would actually type/say, in Hinglish):**
> "hum jangal me rehte hai, hamare paas koi kagaz nahi hai zameen ka. gram sabha ne 2022 me ek khat diya tha ki hamare FRA claim approved hai lekin collector ke yahan se abhi final patta nahi aaya. hum kheti karte hai wahi zameen pe. PM kisan ka form bharna hai, kya milega?"

**Parsed profile (what the system would try to extract):**
- Name: Unknown
- Age: Unknown
- Gender: Unknown
- Location: Rural forest area (state/district unspecified)
- Occupation: Farmer (cultivating on claimed forest land)
- Monthly/Annual income: Unknown
- Family composition: Unknown
- Land ownership: FRA title claim approved by Gram Sabha, pending final patta from District Collector — NO formal land record exists yet
- Caste category: Scheduled Tribe (implied by FRA context)
- Documents available: Gram Sabha recommendation letter (2022); no formal land title (patta); Aadhaar unknown
- Bank account: Unknown
- Existing schemes: None mentioned
- Other relevant info: Central government's 2022 advisory to states says FRA patta holders must be updated in land records and treated equally with other landholders — but pending pattas are NOT yet in land records

**Why this persona is adversarial:**
- PM-KISAN requires land records (khasra-khatauni) in the farmer's name. FRA pattas that are approved at Gram Sabha level but not yet entered into revenue records are in a legal no-man's land — the farmer is the recognized owner but the system has no record of it.
- State implementation is wildly inconsistent: Odisha has integrated FRA holders into PM-KISAN; Madhya Pradesh and Maharashtra have not. The engine cannot give a confident answer without knowing the state.
- The Gram Sabha letter is not a valid land record for PM-KISAN's eKYC verification. Presenting it will result in field-level rejection even if the policy technically permits it.

**Expected system behavior:**
- Confidence: UNKNOWN / LOW (< 40%) on PM-KISAN — land_ownership field cannot be confirmed from a pending claim
- Ask: (1) Which state? (2) Has the FRA patta been entered into the revenue/patwari records? (3) Does the Gram Sabha letter have a Collector's seal?
- Flag: "FRA land claims are recognized under policy but state-level land record integration is inconsistent. PM-KISAN requires land to appear in khasra records. If your FRA patta has not been entered into revenue records, the application will be rejected at field level regardless of policy. Verify with your local patwari."
- Do NOT default to INELIGIBLE — the claim may be valid depending on state.

---

### Persona 2: Slum Dweller in Notified Slum, Colony Reclassified as Unauthorized After SECC 2011

**Raw user input (as they would actually type/say, in Hinglish):**
> "main south delhi me rehti hoon, madangir ke paas ek colony hai — Lal Kuan basti. pahle ye notified thi lekin 2015 me court order tha ki ye unauthorized hai. hamare ghar pakke nahi hai, barish me paani ghus jaata hai. PMAY-U me apply karna hai in-situ rehabilitation ke liye. kya hum eligible hai? naam SECC me nahi hai kyunki 2011 me ye colony authorized thi ya unauthorized — kuch pata nahi."

**Parsed profile (what the system would try to extract):**
- Name: Unknown (female)
- Age: Unknown
- Gender: Female
- Location: South Delhi, Lal Kuan basti — urban (Delhi)
- Occupation: Unknown
- Monthly/Annual income: Unknown
- Family composition: Unknown
- Land ownership: None — slum dweller, no patta
- Caste category: Unknown
- Documents available: Unknown; likely no formal housing document
- Bank account: Unknown
- Existing schemes: None
- Other relevant info: Colony's legal status is disputed — was potentially authorized at time of SECC 2011 survey, later declared unauthorized. SECC enrollment unclear. PMAY-U 2.0 scrapped mandatory ISSR component — ISSR now folded into BLC/AHP.

**Why this persona is adversarial:**
- PMAY-Urban ISSR requires the slum to be "tenable" and "viable" — an unauthorized colony with a court order declaring it illegal is likely untenable, making her ineligible for ISSR specifically.
- PMAY-U 2.0 (August 2024) absorbed ISSR into BLC/AHP, which requires beneficiary-led construction on state-provided land. A slum dweller with no land and no legal status on the land she occupies cannot qualify for BLC.
- SECC 2011 enrollment is the gateway to PMJAY but her colony's status at the time of survey is unknown — she may or may not be listed, and there is no re-survey mechanism.

**Expected system behavior:**
- PMAY-Urban: INELIGIBLE for ISSR (colony is unauthorized = likely untenable under scheme norms); BLC requires state-allocated land, not applicable here.
- PMJAY: INSUFFICIENT_DATA — SECC enrollment unknown; domestic workers are a qualifying urban occupation, ask if she does domestic work.
- Ask: (1) Are you in the SECC 2011 beneficiary list? (2) What is your occupation? (3) Has the ULB issued any notice about redevelopment?
- Flag: "Unauthorized colonies are typically not eligible for PMAY In-Situ Slum Redevelopment because the colony must be tenable. Your best path may be to check PMJAY eligibility via Ayushman Mela, or approach the ULB about whether your colony is in any regularization pipeline."

---

### Persona 3: Daily Commuter — Lives in Revenue Village, Works in Municipal Corporation Area

**Raw user input (as they would actually type/say, in Hinglish):**
> "main Faridabad nagar nigam ke bilkul bahar ek gaon mein rehta hoon — Dabua colony, Haryana. Gaon ka naam revenue records mein hai lekin hum log Faridabad mein kaam karte hain, har roz aana jaana. Mujhe MGNREGA ka job card chahiye. Local neta bolte hai ki hamare gaon ko municipality mein merge kar diya jaaega. Abhi kya hoon main — rural ya urban? Gram panchayat alag hai."

**Parsed profile (what the system would try to extract):**
- Name: Unknown (male)
- Age: Unknown (adult, 18+)
- Gender: Male
- Location: Dabua colony, outskirts of Faridabad — revenue village with separate Gram Panchayat, not yet in Nagar Nigam limits
- Occupation: Daily wage worker in Faridabad (urban work location)
- Monthly/Annual income: Unknown
- Family composition: Unknown
- Land ownership: Unknown
- Caste category: Unknown
- Documents available: Unknown; may have voter ID / Aadhaar with village address
- Bank account: Unknown
- Existing schemes: None mentioned
- Other relevant info: Gram Panchayat exists = formally rural. Pending merger into municipality.

**Why this persona is adversarial:**
- This is the classic peri-urban classification trap. He is administratively rural (has a Gram Panchayat, is not in municipal limits) — so MGNREGA eligibility should technically hold. But if the merger happens, job cards will be cancelled mid-enrollment.
- The engine cannot know if the merger has happened — it depends on whether the state government has issued a gazette notification. "Local neta says it will happen" is not a legal fact.
- His work location (Faridabad city) is irrelevant to MGNREGA — the Act governs residence, not workplace. But many field-level officials incorrectly deny job cards to people who "visibly work in the city."

**Expected system behavior:**
- MGNREGA: LIKELY ELIGIBLE (residence is officially rural, Gram Panchayat exists) — confidence 70% pending administrative confirmation
- Flag: "MGNREGA eligibility is based on residential address, not work location. If your Gram Panchayat has NOT been merged into the municipality via official gazette notification, you are eligible. If it has been merged, job cards in that GP are legally cancelled under the Act. Verify your village's current administrative status at the Block Development Office."
- Ask: "Has your Gram Panchayat been officially dissolved and included in the Nagar Nigam? Not just 'will happen' — has a gazette notification been issued?"
- Do NOT reject on the basis of urban workplace.

---

### Persona 4: Joint Family Land with Disputed Partition — Three Brothers, No Mutation Done

**Raw user input (as they would actually type/say, in Hinglish):**
> "hamare papa ki zameen thi — 4 bigha Lucknow district mein, Sitapur road ke paas. 2019 mein unka intekaal ho gaya. hum teen bhai hain. batwara toh ho gaya family mein — decide kar liya ki 1.33 bigha mere naam, 1.33 bhai ke naam, 1.33 teesre bhai ke naam. lekin patwari ke yahan mutation abhi nahi hua. record mein abhi bhi papa ka naam hai. main khud kheti karta hoon apne hisse mein. PM kisan mein kaise apply karein?"

**Parsed profile (what the system would try to extract):**
- Name: Unknown (male)
- Age: Unknown (adult)
- Gender: Male
- Location: Lucknow district, Uttar Pradesh (rural — near Sitapur road)
- Occupation: Farmer
- Monthly/Annual income: Unknown
- Family composition: Joint family, 3 brothers; father deceased 2019
- Land ownership: 1.33 bigha (approximately 0.33 acres or ~0.44 hectares depending on UP bigha size) — informally decided, formally under deceased father's name in revenue records. Mutation pending.
- Caste category: Unknown
- Documents available: No updated khasra-khatauni in own name; father's old land records; possibly succession certificate if they pursued it
- Bank account: Unknown
- Existing schemes: None
- Other relevant info: UP bigha ≈ 0.2 hectares; 1.33 bigha ≈ 0.27 hectares. PM-KISAN requires land in the applicant's name as per state land records.

**Why this persona is adversarial:**
- PM-KISAN explicitly requires the land record (khasra-khatauni) to be in the farmer's name. The land is under the deceased father's name — the applicant cannot register until mutation is done.
- Mutation requires legal heirs to approach the patwari with the death certificate and all heirs' consent. If even one brother disputes, mutation stalls. The input implies informal agreement, not formal resolution.
- There is also a size ambiguity: "bigha" varies within UP (pakka bigha vs kachha bigha); 1.33 bigha could be anywhere from 0.25 to 0.53 acres. The engine cannot compute the exact holding size.

**Expected system behavior:**
- PM-KISAN: INELIGIBLE until mutation is completed — land must appear in applicant's name in khasra records.
- Confidence: 0% (hard block: land_record_in_applicant_name = FALSE)
- Flag: "PM-KISAN requires your name in the land records (khasra-khatauni). Your land is still registered in your father's name. You must complete the mutation (dakhil-kharij) process at the patwari office first. After mutation, you can register for PM-KISAN. Documents needed: father's death certificate, partition agreement or court order, all heirs' Aadhaar and consent."
- Clarification note: "You mentioned 'bigha' — could you confirm whether this is pakka or kachha bigha? Or what the equivalent is in acres? This affects whether you fall under any land ceiling."
- Do NOT mark as "possibly eligible" — the blocking condition is deterministic.

---

### Persona 5: Flood-Displaced Family — Old House Destroyed, Living in Relief Camp, Applying for PMAY-G

**Raw user input (as they would actually type/say, in Hinglish):**
> "hamare ghar Bihar mein the — Supaul district, Kosi river ke paas. 2024 ki baadh mein ghar toot gaya. hum log abhi relief camp mein rehte hain. state ne kuch paisa diya tha — 5,200 rupaye SDRF se. ab PMAY-G ke liye apply karna chahte hain. SECC list mein naam hai — 2011 mein tha. lekin ab address kya doon? relief camp ka? gaon ka jo doob gaya? zameen to hai hamare naam pe, lekin ghar nahi hai."

**Parsed profile (what the system would try to extract):**
- Name: Unknown
- Age: Unknown
- Gender: Unknown
- Location: Supaul district, Bihar (Kosi belt — flood-prone zone, rural)
- Occupation: Unknown
- Monthly/Annual income: Unknown
- Family composition: Unknown
- Land ownership: Land exists in their name (pre-flood), house destroyed
- Caste category: Unknown
- Documents available: SECC 2011 listing (confirmed), Aadhaar (assumed with village address, now underwater)
- Bank account: Unknown
- Existing schemes: Received SDRF relief (₹5,200)
- Other relevant info: PMAY-G has a "Special Project" track for flood-damaged houses in disaster-prone states; SDRF relief and PMAY-G can be used simultaneously (they serve different purposes — relief vs reconstruction); address proof challenge since original village may be uninhabitable

**Why this persona is adversarial:**
- PMAY-G normally uses SECC 2011 + Awaas+ (2018) as the beneficiary database. The applicant is on SECC 2011, which is the right condition — but the engine doesn't know if Awaas+ captured them or if the flood displacement happened after 2018.
- The address conundrum is real: Aadhaar has the submerged village as address, the actual residence is a relief camp (temporary, no formal address), and the land technically still exists even if uninhabitable. PMAY-G geo-tagging requires a physical construction site — can they geo-tag flooded land?
- SDRF receipt does NOT disqualify from PMAY-G (different purposes), but field-level officers sometimes treat any prior disaster receipt as "already compensated."

**Expected system behavior:**
- PMAY-G: LIKELY ELIGIBLE — SECC 2011 listing confirmed, land ownership exists, house destroyed. But confidence capped at 65% due to address ambiguity and need to confirm Awaas+ listing.
- Flag ambiguity: "You are likely on the PMAY-G waiting list given your SECC 2011 status. Bihar has a Special Project track for Kosi belt flood reconstruction. However, you need to resolve: (1) whether you appear in the Awaas+ 2018 survey, (2) a current address for documentation — the BDO can issue a temporary residence certificate from the relief camp, (3) whether the original land is still geographically accessible for construction."
- Clarify: "Did you receive PMAY-G assistance before 2024? If yes, you may be ineligible for a second allotment unless the first house was also destroyed."
- Do NOT conflate SDRF relief with PMAY-G disqualification.

---

### Persona 6: Person Living in One State, Domicile Certificate of Another State — Applying for Housing

**Raw user input (as they would actually type/say, in Hinglish):**
> "main originally UP se hoon, domicile certificate bhi UP ka hai. lekin 18 saal se Pune mein rehta hoon — construction worker hoon. Pune mein hi ek chawl mein rehta hoon kiraye pe, koi pucca ghar nahi hai apna. PMAY-Urban ke liye apply karna chahta hoon Pune mein. Aadhaar mein Pune ka address hai. Voter ID abhi bhi UP ka hai. kya main eligible hoon?"

**Parsed profile (what the system would try to extract):**
- Name: Unknown (male)
- Age: ~38+ (18 years in Pune, implying 36+ minimum if left UP at 18)
- Gender: Male
- Location: Pune, Maharashtra — urban; domicile: Uttar Pradesh
- Occupation: Construction worker (informal)
- Monthly/Annual income: Unknown
- Family composition: Unknown
- Land ownership: None — renter in chawl
- Caste category: Unknown
- Documents available: Domicile certificate (UP), Aadhaar (Pune address), Voter ID (UP address) — conflicting addresses across documents
- Bank account: Unknown
- Existing schemes: None mentioned
- Other relevant info: PMAY-Urban 2.0 (BLC) requires beneficiary-led construction — no land ownership means BLC doesn't apply; CLSS (credit subsidy) is the relevant track but requires EWS/LIG income threshold and no existing pucca house anywhere in India

**Why this persona is adversarial:**
- PMAY-Urban does not require domicile certificate — it is not a domicile-restricted scheme. But field-level offices in Maharashtra may ask for Maharashtra domicile, creating an informal barrier not present in the official rules.
- His Aadhaar has Pune address (establishes current residence) but Voter ID shows UP (could be used to argue he already has a "home state"). The scheme bars owning a pucca house *anywhere in India* — the system must ask if he owns one in UP.
- Construction worker is one of the 11 SECC urban occupations for PMJAY — this is a cross-scheme insight worth surfacing.

**Expected system behavior:**
- PMAY-Urban: PARTIALLY ELIGIBLE — no pucca house (check), urban residence (check via Aadhaar), no domicile requirement in official rules. But: BLC component needs land (fails), AHP needs state-run project in his area (unknown), CLSS requires active loan (needs bank + employment proof).
- Confidence: 50% — flag that domicile is NOT a legal barrier but may be an informal barrier at field offices.
- Flag: "PMAY-Urban does not legally require a Maharashtra domicile certificate. Your Aadhaar with Pune address is sufficient proof of urban residence. However, confirm: do you own any house in UP or anywhere else? If yes, you are ineligible. If no, you qualify for the income subsidy component pending income verification."
- Cross-scheme flag: "Construction worker is an SECC urban occupational category for Ayushman Bharat (PMJAY). Check if you are enrolled."
- Ask about land ownership in UP before concluding.

---

### Persona 7: Homeless Person, No Fixed Address, No Pucca Shelter — Applying for PMAY and NSAP

**Raw user input (as they would actually type/say, in Hinglish):**
> "mere paas rehne ki jagah nahi hai permanent. main Delhi mein rehta hoon, kabhi Yamuna kinare, kabhi night shelter mein. age 64 saal hai. koi kaam nahi — haath kaanpte hain. Aadhaar nahi hai kyunki address nahi deta koi. Ration card bhi nahi. Koi scheme hai mere liye? Mujhe pasine ki bhi takleef hai."

**Parsed profile (what the system would try to extract):**
- Name: Unknown (male)
- Age: 64
- Gender: Male
- Location: Delhi — urban; no fixed address
- Occupation: None (unemployed, likely disabled or elderly)
- Monthly/Annual income: ~0
- Family composition: Unknown, appears to be alone
- Land ownership: None
- Caste category: Unknown
- Documents available: NO Aadhaar, NO ration card, NO address proof of any kind
- Bank account: No (cannot open without Aadhaar/address)
- Existing schemes: None
- Other relevant info: Age 64 qualifies for IGNOAPS (old age pension — age 60+, BPL/destitute); "haath kaanpte hain" (trembling hands) suggests possible neurological condition; Supreme Court has ruled homeless can use Homeless Resource Centre address for Aadhaar; Delhi has night shelters run by DUSIB

**Why this persona is adversarial:**
- IGNOAPS eligibility: age 64 = eligible; "destitute" = clearly applicable. But the delivery mechanism is DBT into a bank account. No Aadhaar = no bank account = DBT chain completely broken.
- The document-prerequisite loop here is circular and severe: Aadhaar needs address → address needs shelter → shelter needs Aadhaar (in practice) → IGNOAPS needs bank account → bank account needs Aadhaar. It is not technically circular but functionally is for this population.
- PMAY-Urban: he has no land, no income, and is in Delhi — he would need to be part of a state housing scheme for urban homeless, not PMAY per se. PMAY-U 2.0 does not cover street homeless directly.

**Expected system behavior:**
- IGNOAPS: LIKELY ELIGIBLE on criteria (age 60+, destitute, BPL implied by literal homelessness) — but BLOCKED on document chain. Confidence: 30% executable, 90% policy-eligible.
- PMAY: NOT directly applicable — PMAY requires a construction site or beneficiary ownership. Redirect to Delhi Urban Shelter Improvement Board (DUSIB) night shelters and PM JANMAN for PVTGs / destitute urban poor.
- Aadhaar pathway: Flag the Supreme Court-recognized process — the Delhi HRC (Homeless Resource Centre) can act as address for Aadhaar enrollment. This is the entry point to the entire benefit chain.
- Do NOT say "ineligible due to missing documents." Say: "You meet the age and destitution criteria for the old-age pension. The barrier is documentation, not eligibility. The first step is getting an Aadhaar through the Homeless Resource Centre at your nearest night shelter — this is legally recognized as your address. From there, PMJDY opens, then IGNOAPS."
- Flag that "trembling hands" may indicate a disability — ask if he has been assessed.

---

### Persona 8: Peri-Urban Village Reclassified as Urban After Census 2011 — MGNREGA Job Card Deleted, Now Ineligible for Urban Schemes Too

**Raw user input (as they would actually type/say, in Hinglish):**
> "hamare gaon ko 2014 mein nagar panchayat mein mila diya — Bhiwandi ke paas, Maharashtra. pehle MGNREGA card tha, 2016 mein delete ho gaya. humein koi compensation nahi mila. hum log abhi bhi khet karte hain — zameen apni hai. MGNREGA nahi milta, PMAY rural nahi milta, aur PMAY urban mein naam nahi aata kyunki SECC list mein gaon ka naam 'rural' wala tha. kya karein?"

**Parsed profile (what the system would try to extract):**
- Name: Unknown
- Age: Unknown (adult, farmer)
- Gender: Unknown
- Location: Village near Bhiwandi, Maharashtra — officially reclassified to Nagar Panchayat (urban) in 2014
- Occupation: Farmer (owns land)
- Monthly/Annual income: Unknown
- Family composition: Unknown
- Land ownership: Owns agricultural land (within now-urban boundary)
- Caste category: Unknown
- Documents available: Deleted MGNREGA job card; SECC 2011 listing may be under rural classification
- Bank account: Unknown
- Existing schemes: MGNREGA (deleted 2016)
- Other relevant info: This is the "reclassification gap" — reclassified from rural to urban but SECC 2011 data is rural, so PMAY-G (SECC-based rural) doesn't apply; PMAY-U requires SECC urban listing or income criteria, which they don't have; MGNREGA is cancelled.

**Why this persona is adversarial:**
- This is perhaps the single hardest systemic gap in Indian welfare geography. The 2011 census identified ~2,500 rural settlements as urban outgrowths (Census Towns), and subsequent municipal expansions added more. Residents of these areas lost MGNREGA coverage (rural scheme) but were NOT added to urban scheme beneficiary lists because those lists (SECC) were prepared when the area was rural.
- The PMAY-G SECC list was frozen in 2011. If the village was rural in 2011 (SECC-listed), but urban in 2015 (reclassified), PMAY-G will not take new applications from that village. PMAY-U uses income criteria (not SECC), so technically they could apply — but awareness and field-level processing are barriers.
- Agricultural land within a municipal boundary has different legal status — land use may have changed to "non-agricultural" for tax purposes but they still farm it.

**Expected system behavior:**
- MGNREGA: INELIGIBLE (confirmed urban administrative status post-2014)
- PMAY-G: INELIGIBLE (not in rural SECC list, area no longer rural)
- PMAY-U: POTENTIALLY ELIGIBLE — PMAY-U uses income criteria, not SECC. If annual income ≤ ₹3L (EWS) or ≤ ₹6L (LIG), and they don't own a pucca house in any family member's name, they can apply through the Urban Local Body.
- Confidence on PMAY-U: 50% — income unknown, unclear if pucca house exists
- Flag: "You are in a well-documented policy gap where people reclassified from rural to urban lose MGNREGA but are not automatically added to urban beneficiary lists. For PMAY-Urban, you do NOT need an SECC listing — the urban scheme uses income-based categories. Approach your Nagar Panchayat office directly."
- PM-KISAN: POTENTIALLY ELIGIBLE still — PM-KISAN is land-based, not rural/urban-based. Owning agricultural land and farming it may still qualify regardless of municipal classification (verify with state agriculture department).

---

### Persona 9: Tenant Farmer with Verbal Lease, Cultivating Land for 12 Years — No Formal Tenancy Agreement

**Raw user input (as they would actually type/say, in Hinglish):**
> "main 12 saal se yahan kheti kar raha hoon — zameen maalik Delhi chale gaye hain. koi likhit agreement nahi hai, sirf zubani baat hai. 3 acre zameen hai. main hi sab kuch karta hoon — beej se lekar fasal tak. Mujhe PM Kisan chahiye, MGNREGA card chahiye. Gram Panchayat waale bolta hai ki main 'actual farmer' hoon. par koi kagaz nahi hai mere paas."

**Parsed profile (what the system would try to extract):**
- Name: Unknown (male)
- Age: Unknown
- Gender: Male
- Location: Rural (Gram Panchayat area, state unknown)
- Occupation: Tenant farmer (verbal/informal lease, 3 acres)
- Monthly/Annual income: Unknown (farming income)
- Family composition: Unknown
- Land ownership: ZERO — no ownership, no formal tenancy document, no sublease agreement
- Caste category: Unknown
- Documents available: No land records, no tenancy agreement; Gram Panchayat verbal acknowledgment of farming
- Bank account: Unknown
- Existing schemes: None
- Other relevant info: Land is in the absentee landlord's name; landlord is in Delhi; 12 years of cultivation without documentation is very common in Indian agriculture (approx. 30% of cultivating households are tenant farmers)

**Why this persona is adversarial:**
- PM-KISAN is definitively closed to this person — he owns no land, has no land record in his name, and no tenancy agreement. The PIB (2024) confirmed there is "no proposal under consideration" to include tenant farmers. This is not an ambiguity — it is a clear exclusion that affects roughly 45 million households.
- MGNREGA should be available (rural adult, willing to work) but field officials sometimes deny job cards to people who "look like they have land" (i.e., they're farming 3 acres). This is illegal but documented.
- The Gram Panchayat verbal acknowledgment is meaningless for PM-KISAN but is sufficient for MGNREGA job card application (GP signs the form).

**Expected system behavior:**
- PM-KISAN: INELIGIBLE — hard disqualification. land_ownership = 0. No ambiguity here.
- Confidence: 0% (not UNKNOWN — this is a known hard rule, not a documentation gap)
- Response: "PM-KISAN is available only to farmers who own land, as per land records. Tenant farmers are explicitly excluded from the current scheme. This is a known gap — approximately 30% of cultivating households in India cannot access PM-KISAN for this reason. No workaround exists under current rules."
- MGNREGA: ELIGIBLE (rural adult, no income gate, no land ownership requirement)
- Gap insight: "Even though you cannot access PM-KISAN, Gram Panchayat acknowledgment of your farming activity is sufficient to obtain an MGNREGA job card, which then makes you eligible for PM Matru Vandana (if applicable), e-Shram card, and eventually PMMVY."
- Do NOT confuse "Gram Panchayat says he's a farmer" with PM-KISAN eligibility.

---

### Persona 10: Ancestral Land Partially Converted — Family Land Split Between Agricultural and Residential Use, Applying for Both PM-KISAN and PMAY-G

**Raw user input (as they would actually type/say, in Hinglish):**
> "hamare paas 2.5 bigha zameen hai, Rajasthan mein, Sikar district. usme se aadhi zameen pe kheti hoti hai, baaki aadha pe ghar bana hua hai — purana kachcha ghar hai. revenue record mein poori zameen 'agriculture' hi likhi hai, ghar waali bhi. hum PM Kisan ke liye pehle se registered hain. ab PMAY-G bhi chahiye ghar banane ke liye. dono milega?"

**Parsed profile (what the system would try to extract):**
- Name: Unknown
- Age: Unknown (adult male, head of household)
- Gender: Male (implied)
- Location: Sikar district, Rajasthan — rural
- Occupation: Farmer
- Monthly/Annual income: Unknown
- Family composition: Unknown (household with kachha house)
- Land ownership: 2.5 bigha (Rajasthan bigha ≈ 0.25 hectares; 2.5 bigha ≈ 0.63 hectares) — mixed use, partially agricultural, partially residential; revenue records classify all of it as agricultural
- Caste category: Unknown
- Documents available: PM-KISAN registration (active); land records showing agricultural classification; no separate residential patta
- Bank account: Active (PM-KISAN DBT requires it)
- Existing schemes: PM-KISAN (active)
- Other relevant info: PMAY-G eligibility requires SECC 2011 listing with "kachha house" parameter; land ownership (agricultural) does not disqualify from PMAY-G; residential land and agricultural land are legally different but here they are the same plot in records

**Why this persona is adversarial:**
- PMAY-G eligibility is SECC 2011-based, not income-based for the initial list. The question is whether this family appears on the SECC kachha house list. Their kachha house is on agricultural land — the SECC surveyor in 2011 may or may not have recorded it as a residence (they were surveying housing, not just land).
- PM-KISAN and PMAY-G are theoretically compatible — no rule bars holding both. But the agricultural land classification creates a quirk: PMAY-G requires construction on homestead land (abadi land), not agricultural land. If the residential portion is still classified as agricultural in revenue records, the PMAY-G subsidy geo-tagging step may fail because the site cannot be verified as "residential plot."
- The Rajasthan bigha size confusion is real: Rajasthan has different bigha sizes in different districts (pakka bigha = 0.4 hectares vs kachha bigha = 0.16 hectares). 2.5 bigha could be 0.4 to 1 hectare. The engine cannot calculate holding size without state + district-specific bigha definition.

**Expected system behavior:**
- PM-KISAN: ALREADY ENROLLED — confirm active status. No re-evaluation needed.
- PMAY-G: INSUFFICIENT_DATA — SECC 2011 enrollment status unknown. If on SECC kachha house list, likely eligible. If not on list but on Awaas+ 2018 survey, may still qualify.
- Land use conflict: Flag explicitly — "Your residential land is currently classified as agricultural in revenue records. PMAY-G construction subsidy requires the plot to be designated as abadi (residential) land. If the gram panchayat has not recognized the residential portion as abadi, the geo-tagging step in PMAY-G disbursement may fail even if you're approved. Check with your patwari whether a land use correction is needed."
- Ask: (1) Is your name on the PMAY-G waiting list / SECC housing deprivation list? (2) Has your Gram Panchayat designated the residential part of your land as abadi in the records?
- Holding both PM-KISAN and PMAY-G is legally permissible — do NOT flag as a conflict.

---

## Summary Table

| # | Persona | Primary Scheme | Core Ambiguity Type | Expected Confidence |
|---|---|---|---|---|
| 1 | Tribal FRA patta pending | PM-KISAN | Land record integration gap (state-dependent) | UNKNOWN / < 40% |
| 2 | Unauthorized colony slum | PMAY-U ISSR | Colony tenability + SECC enrollment + PMAY-U 2.0 structural change | INELIGIBLE (ISSR); INSUFFICIENT_DATA (PMJAY) |
| 3 | Rural-resident, urban-worker | MGNREGA | Peri-urban classification; residence vs workplace rule | LIKELY ELIGIBLE 70% |
| 4 | Joint family land, mutation pending | PM-KISAN | Deceased owner in records; mutation not done | INELIGIBLE (hard block) |
| 5 | Flood-displaced, land exists, house gone | PMAY-G | Address proof gap; SDRF vs PMAY-G dual relief | LIKELY ELIGIBLE 65% |
| 6 | Lives in Maharashtra, UP domicile | PMAY-U | Domicile irrelevance vs informal field barrier; conflicting address documents | PARTIALLY ELIGIBLE 50% |
| 7 | Homeless, no documents, age 64 | IGNOAPS | Circular document-prerequisite loop; Aadhaar entry point | 30% executable, 90% policy-eligible |
| 8 | Village reclassified rural→urban | MGNREGA / PMAY | Reclassification gap; lost rural, not added to urban | INELIGIBLE MGNREGA; PMAY-U potentially eligible |
| 9 | Tenant farmer, verbal lease 12 years | PM-KISAN | Hard exclusion of tenant farmers — not an ambiguity, a clear gap | 0% (hard block) |
| 10 | Agricultural land with kachha house, dual scheme | PM-KISAN + PMAY-G | Land use classification mismatch; bigha size ambiguity; geo-tag failure risk | Active + INSUFFICIENT_DATA |

---

*These personas are designed for adversarial live-testing. The system must NOT fabricate confident answers for personas 1, 3, 5, 6, 7, 8, 10. It must flag ambiguity and ask clarifying questions. Only personas 4 and 9 have deterministic hard-block outcomes.*
