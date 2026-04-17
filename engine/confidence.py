from engine.models import RuleResult, EligibilityStatus, MatchResult

# Ambiguity penalties from docs/ambiguity_map.md Section 6
AMBIGUITY_PENALTIES = {
    "bpl_unverified": 10,
    "secc_unknown": 8,
    "family_definition": 5,
    "urban_rural_boundary": 8,
    "income_self_declared": 3,
    "document_dependency": 5,
    "disability_threshold": 10,
    "occupation_subjective": 5,
    "scheme_version_unclear": 3,
    "land_ceiling_contradictory": 5,
}

# Critical fields per scheme — missing these costs more
CRITICAL_FIELDS = {
    "pm_kisan": ["occupation", "land_ownership_acres", "income_tax_payer"],
    "mgnrega": ["urban_rural", "age"],
    "pmjay": ["secc_2011_eligible", "age"],
    "pmay_urban": ["urban_rural", "annual_income", "owns_house_anywhere"],
    "pmuy": ["gender", "bpl_or_priority_category", "existing_lpg_in_household"],
    "pmjdy": ["age", "indian_citizen"],
    "apy": ["age", "income_tax_payer", "bank_account_active"],
    "pmsby": ["age", "bank_account_active"],
    "pmjjby": ["age", "bank_account_active", "aadhaar_linked_to_bank"],
    "ssy": ["child_gender", "child_age"],
    "pmmvy": ["gender", "pregnant_or_lactating", "meets_category_criteria"],
    "nsap_ignoaps": ["age", "bpl_or_destitute"],
    "nsap_ignwps": ["marital_status", "age", "bpl_status"],
    "nsap_igndps": ["disability_percentage", "bpl_status"],
    "nsap_nfbs": ["primary_breadwinner_death", "bpl_status"],
    "pm_vishwakarma": ["occupation", "in_formal_employment"],
    "pm_svanidhi": ["occupation", "urban_rural", "has_vending_credential"],
    "samagra_shiksha": ["enrolled_in_govt_or_aided_school"],
}


def compute_confidence(result: MatchResult) -> MatchResult:
    total_rules = len(result.rule_evaluations)
    if total_rules == 0:
        result.confidence = 0
        result.status = EligibilityStatus.INSUFFICIENT_DATA
        return result

    # Hard disqualifier = instant 0
    hard_fails = [r for r in result.rule_evaluations
                  if r.result == RuleResult.FAIL and r.is_hard_disqualifier]
    if hard_fails:
        result.confidence = 0
        result.status = EligibilityStatus.INELIGIBLE
        reasons = [f"{r.rule_name}: expected {r.expected}, got {r.actual}" for r in hard_fails]
        result.disqualification_reason = "; ".join(reasons)
        return result

    passed = len(result.passed_rules)
    failed = len(result.failed_rules)  # only soft fails remain here
    unknown = len(result.unknown_rules)

    # Base confidence from field completeness
    base_confidence = int((passed / total_rules) * 100)

    # Soft fail penalty — each soft fail reduces confidence but doesn't disqualify
    soft_fail_penalty = failed * 15

    # Ambiguity penalty from ambiguous fields
    ambiguity_penalty = 0
    for amb_field in result.ambiguous_fields:
        penalty_key = amb_field.get("penalty_key", "")
        ambiguity_penalty += AMBIGUITY_PENALTIES.get(penalty_key, 5)

    # Missing field penalty — critical fields penalized more
    missing_penalty = 0
    critical = CRITICAL_FIELDS.get(result.scheme_id, [])
    for mf in result.missing_fields:
        if mf in critical:
            missing_penalty += 15
        else:
            missing_penalty += 5

    final_confidence = max(0, base_confidence - ambiguity_penalty - missing_penalty - soft_fail_penalty)
    result.confidence = min(100, final_confidence)

    # Status thresholds
    if result.confidence >= 80:
        result.status = EligibilityStatus.ELIGIBLE
    elif result.confidence >= 60:
        result.status = EligibilityStatus.LIKELY_ELIGIBLE
    else:
        result.status = EligibilityStatus.INSUFFICIENT_DATA

    return result


def generate_explanation(result: MatchResult) -> str:
    lines = []
    lines.append(f"## {result.scheme_name}")
    lines.append(f"**Status:** {result.status.value.replace('_', ' ').title()}")
    lines.append(f"**Confidence:** {result.confidence}%")

    if result.disqualification_reason:
        lines.append(f"\n**Disqualified:** {result.disqualification_reason}")
        return "\n".join(lines)

    if result.passed_rules:
        lines.append("\n**Rules passed:**")
        for r in result.passed_rules:
            lines.append(f"  ✅ {r.rule_name}: {r.actual} (required: {r.expected})")

    if result.unknown_rules:
        lines.append("\n**Missing information:**")
        for r in result.unknown_rules:
            lines.append(f"  ❓ {r.rule_name}: not provided (required: {r.expected})")

    if result.ambiguous_fields:
        lines.append("\n**Ambiguity warnings:**")
        for a in result.ambiguous_fields:
            lines.append(f"  ⚠️ {a.get('field', 'unknown')}: {a.get('note', '')}")

    if result.gap_analysis:
        lines.append(f"\n**What you'd need:** {result.gap_analysis}")

    if result.documents_needed:
        lines.append("\n**Documents required:**")
        for d in result.documents_needed:
            lines.append(f"  📄 {d}")

    return "\n".join(lines)
