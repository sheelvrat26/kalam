"""
Field Impact Analyzer — determines which missing fields would unlock the most schemes.

After each extraction round, run the matcher speculatively and compute:
1. Which missing fields block the most schemes from moving to ELIGIBLE
2. Prioritized question list for the conversational layer
3. Session diagnostics for post-session analysis
"""

from engine.models import Profile, EligibilityStatus
from engine.matcher import match_profile
from engine.confidence import CRITICAL_FIELDS


# Human-readable question templates for each field
FIELD_QUESTIONS = {
    "age": "Aapki umar kitni hai? (What is your age?)",
    "gender": "Aap male hain ya female? (What is your gender?)",
    "marital_status": "Kya aap shaadi-shuda hain? (Are you married/single/widowed?)",
    "state": "Aap kis state mein rehte hain? (Which state do you live in?)",
    "urban_rural": "Aap gaon mein rehte hain ya sheher mein? (Rural or urban?)",
    "occupation": "Aap kya kaam karte hain? (What is your occupation?)",
    "annual_income": "Aapki saalana ya mahaane kamai kitni hai? (What is your income?)",
    "income_tax_payer": "Kya aap income tax bharte hain? (Do you pay income tax?)",
    "bpl_status": "Kya aap BPL category mein aate hain? (Are you below poverty line?)",
    "ration_card_type": "Aapke paas kaun sa ration card hai — Antyodaya, BPL, ya APL?",
    "secc_2011_eligible": "Kya aapka naam SECC 2011 list mein hai? (Agar pata nahi toh koi baat nahi)",
    "land_ownership_acres": "Kya aapke paas zameen hai? Kitni? (Do you own land? How much?)",
    "owns_house_anywhere": "Kya aapka ya aapke parivaar ka kahi pakka ghar hai? (Do you own a pucca house?)",
    "has_bank_account": "Kya aapka bank account hai? (Do you have a bank account?)",
    "bank_account_active": "Kya aapka bank account active hai? (Is it active?)",
    "has_aadhaar": "Kya aapke paas Aadhaar card hai?",
    "aadhaar_linked_to_bank": "Kya aapka Aadhaar bank account se link hai?",
    "pregnant_or_lactating": "Kya aap pregnant hain ya breastfeeding kar rahi hain?",
    "child_gender": "Kya aapke bacche hain? Beta ya beti?",
    "child_age": "Aapke bacche ki umar kitni hai?",
    "disability_percentage": "Kya aapko koi disability hai? Kitne percent?",
    "caste_category": "Aapki category kya hai — General, SC, ST, OBC?",
    "regular_govt_employee": "Kya aap sarkari naukri mein hain?",
    "in_formal_employment": "Kya aap kisi company ya organization mein kaam karte hain (formal job)?",
    "has_vending_credential": "Kya aapke paas vending certificate ya vendor ID hai?",
    "existing_lpg_in_household": "Kya aapke ghar mein pehle se LPG gas connection hai?",
    "willing_to_do_unskilled_manual_work": "Kya aap mazdoori karne ko taiyar hain? (MGNREGA ke liye)",
    "has_eshram_card": "Kya aapke paas e-Shram card hai?",
    "has_mgnrega_job_card": "Kya aapke paas MGNREGA job card hai?",
    "family_ssy_accounts": "Kya aapke parivaar mein kisi beti ka Sukanya Samriddhi account hai?",
    "primary_breadwinner_death": "Kya parivaar ke mukhya kamaane waale ka dehant hua hai?",
    "constitutional_office_holder": None,  # unlikely to ask
    "monthly_pension_gte_10000": None,
    "professional_license": None,
    "institutional_landholder": None,
}


def compute_field_impact(all_fields):
    """
    Run the matcher with current fields and analyze which missing fields
    would unlock the most schemes.

    Returns:
        dict with:
            - priority_fields: list of (field, impact_score, schemes_affected, question)
            - current_results: summary of current eligibility state
            - schemes_blocked_by: {field: [scheme_names]}
    """
    # Build current profile
    profile = Profile()
    for k, v in all_fields.items():
        if hasattr(profile, k) and v is not None:
            setattr(profile, k, v)

    # Run matcher with current info
    results = match_profile(profile)

    # Analyze: for each scheme that's INSUFFICIENT_DATA or LIKELY_ELIGIBLE,
    # which missing fields would help?
    field_to_schemes = {}  # field -> list of scheme names it blocks

    for r in results:
        if r.status in (EligibilityStatus.INSUFFICIENT_DATA, EligibilityStatus.LIKELY_ELIGIBLE):
            for field in r.missing_fields:
                if field not in all_fields:  # actually missing from user input
                    if field not in field_to_schemes:
                        field_to_schemes[field] = []
                    field_to_schemes[field].append(r.scheme_name)

    # Score each field by: number of schemes it blocks * criticality weight
    priority = []
    for field, schemes in field_to_schemes.items():
        # Higher score if the field is critical for those schemes
        critical_count = sum(
            1 for sid, cfields in CRITICAL_FIELDS.items()
            if field in cfields
        )
        impact_score = len(schemes) * 2 + critical_count * 3
        question = FIELD_QUESTIONS.get(field)
        if question:  # only include fields we know how to ask about
            priority.append((field, impact_score, schemes, question))

    # Sort by impact descending
    priority.sort(key=lambda x: -x[1])

    # Current state summary
    eligible_count = sum(1 for r in results if r.status == EligibilityStatus.ELIGIBLE)
    likely_count = sum(1 for r in results if r.status == EligibilityStatus.LIKELY_ELIGIBLE)
    insufficient_count = sum(1 for r in results if r.status == EligibilityStatus.INSUFFICIENT_DATA)
    ineligible_count = sum(1 for r in results if r.status == EligibilityStatus.INELIGIBLE)

    return {
        "priority_fields": priority,
        "current_results": {
            "eligible": eligible_count,
            "likely": likely_count,
            "insufficient": insufficient_count,
            "ineligible": ineligible_count,
            "total": len(results),
        },
        "schemes_blocked_by": field_to_schemes,
    }


def format_priority_hint(impact, top_n=3):
    """
    Format the top-N priority fields into a hint string for the conversation prompt.
    This tells the LLM exactly what to ask about and why.
    """
    if not impact["priority_fields"]:
        return "All important fields collected. Ask if user wants to check results."

    lines = []
    current = impact["current_results"]
    lines.append(
        f"Current: {current['eligible']} eligible, {current['likely']} likely, "
        f"{current['insufficient']} need more info, {current['ineligible']} ineligible "
        f"(out of {current['total']} schemes)"
    )

    lines.append(f"\nSUGGESTED fields to ask about (only if NOT already answered):")
    for field, score, schemes, question in impact["priority_fields"][:top_n]:
        scheme_names = ", ".join(schemes[:3])
        extra = f" +{len(schemes)-3} more" if len(schemes) > 3 else ""
        lines.append(f"  - {field} (unlocks: {scheme_names}{extra})")
        lines.append(f"    Suggested question: \"{question}\"")

    return "\n".join(lines)


def session_diagnostics(all_fields, results=None):
    """
    Post-session diagnostics for troubleshooting and improvement.

    Returns a dict with:
        - fields_collected: what we got
        - fields_missed: what we could have asked but didn't
        - scheme_outcomes: per-scheme verdict
        - improvement_opportunities: specific actions that would have helped
    """
    if results is None:
        profile = Profile()
        for k, v in all_fields.items():
            if hasattr(profile, k) and v is not None:
                setattr(profile, k, v)
        results = match_profile(profile)

    # All fields the matcher checked across all schemes
    all_checked_fields = set()
    all_missing_in_matcher = set()
    for r in results:
        for rule in r.rule_evaluations:
            all_checked_fields.add(rule.field)
        for field in r.missing_fields:
            all_missing_in_matcher.add(field)

    # Fields we never collected but the matcher needed
    missed_fields = all_missing_in_matcher - set(all_fields.keys())

    # Per-scheme outcomes
    scheme_outcomes = []
    for r in results:
        outcome = {
            "scheme": r.scheme_name,
            "status": r.status.value,
            "confidence": r.confidence,
            "missing": r.missing_fields,
            "failed_rules": [f"{rule.rule_name}: expected {rule.expected}, got {rule.actual}"
                             for rule in r.failed_rules],
        }
        scheme_outcomes.append(outcome)

    # Improvement opportunities
    improvements = []
    for field in missed_fields:
        schemes_needing = []
        for r in results:
            if field in r.missing_fields and r.status != EligibilityStatus.INELIGIBLE:
                schemes_needing.append(r.scheme_name)
        if schemes_needing:
            improvements.append({
                "field": field,
                "would_help": schemes_needing,
                "question": FIELD_QUESTIONS.get(field, f"Ask about {field}"),
            })

    improvements.sort(key=lambda x: -len(x["would_help"]))

    return {
        "fields_collected": list(all_fields.keys()),
        "fields_collected_count": len(all_fields),
        "fields_missed": list(missed_fields),
        "fields_missed_count": len(missed_fields),
        "scheme_outcomes": scheme_outcomes,
        "improvement_opportunities": improvements,
    }
