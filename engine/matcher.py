from copy import copy
from engine.models import Profile, MatchResult, EligibilityStatus
from engine.confidence import compute_confidence, generate_explanation
from engine.schemes import ALL_SCHEMES


def preprocess_profile(profile: Profile) -> Profile:
    """Infer missing fields from available data. Conservative inferences only."""
    p = copy(profile)

    # Bank: if has_bank_account=True, presume active (unless explicitly frozen)
    if p.has_bank_account is True and p.bank_account_active is None:
        p.bank_account_active = True
    if p.bank_account_active is True and p.has_bank_account is None:
        p.has_bank_account = True

    # Age: if adult markers present but age unknown, infer >= 18
    adult_markers = [
        p.marital_status is not None,
        p.occupation is not None,
        p.land_ownership_acres is not None and p.land_ownership_acres > 0,
        p.pregnant_or_lactating is True,
        p.child_gender is not None,
        p.income_tax_payer is not None,
        p.in_formal_employment is not None,
    ]
    if p.age is None and any(adult_markers):
        p.age = 18  # conservative minimum

    # Rural adult presumed willing to do manual work (MGNREGA context)
    if (p.urban_rural == "rural" and p.age is not None and p.age >= 18
            and p.willing_to_do_unskilled_manual_work is None):
        p.willing_to_do_unskilled_manual_work = True

    # SECC inference: SC/ST rural OR BPL households very likely SECC-included
    if p.secc_2011_eligible is None:
        if p.caste_category in ("sc", "st") and p.urban_rural == "rural":
            p.secc_2011_eligible = True
        elif p.bpl_status is True:
            p.secc_2011_eligible = True  # BPL ↔ SECC overlap is ~85%

    # Aadhaar-bank linking: mandatory since ~2017 for most accounts
    if (p.aadhaar_linked_to_bank is None
            and p.has_aadhaar is True
            and p.has_bank_account is True):
        p.aadhaar_linked_to_bank = True

    return p


def match_profile(profile: Profile) -> list[MatchResult]:
    profile = preprocess_profile(profile)
    results = []
    for scheme in ALL_SCHEMES:
        result = scheme.check_eligibility(profile)
        result = compute_confidence(result)
        result.explanation = generate_explanation(result)
        results.append(result)

    # Sort: eligible first, then likely, then insufficient, then ineligible
    # Within each tier, sort by confidence descending
    tier_order = {
        EligibilityStatus.ELIGIBLE: 0,
        EligibilityStatus.LIKELY_ELIGIBLE: 1,
        EligibilityStatus.INSUFFICIENT_DATA: 2,
        EligibilityStatus.INELIGIBLE: 3,
    }
    results.sort(key=lambda r: (tier_order.get(r.status, 4), -r.confidence))
    return results


ACTIONABLE_FIELDS = {
    "bank_account_active", "has_bank_account", "aadhaar_linked_to_bank",
    "has_vending_credential", "has_aadhaar", "has_eshram_card",
    "has_mgnrega_job_card", "willing_to_do_unskilled_manual_work",
}


def _is_actionable(result: MatchResult) -> bool:
    """A result is actionable if all missing/unknown fields are obtainable prerequisites."""
    if not result.missing_fields:
        return False
    return all(f in ACTIONABLE_FIELDS for f in result.missing_fields)


def match_and_format(profile: Profile) -> str:
    results = match_profile(profile)
    lines = ["# Scheme Eligibility Report\n"]

    eligible = [r for r in results if r.status == EligibilityStatus.ELIGIBLE]
    likely = [r for r in results if r.status == EligibilityStatus.LIKELY_ELIGIBLE]
    insufficient = [r for r in results if r.status == EligibilityStatus.INSUFFICIENT_DATA]
    ineligible = [r for r in results if r.status == EligibilityStatus.INELIGIBLE]

    if eligible:
        lines.append(f"## ✅ Eligible ({len(eligible)} schemes)\n")
        for r in eligible:
            lines.append(r.explanation + "\n")

    if likely:
        lines.append(f"## 🟡 Likely Eligible — Verify Details ({len(likely)} schemes)\n")
        for r in likely:
            lines.append(r.explanation + "\n")

    # Split insufficient into actionable (only soft fails) vs truly unknown
    actionable = [r for r in insufficient if _is_actionable(r)]
    truly_unknown = [r for r in insufficient if not _is_actionable(r)]

    if actionable:
        lines.append(f"## 🔧 May Apply After Action ({len(actionable)} schemes)\n")
        lines.append("*These schemes may apply if you complete a specific step (e.g., open bank account, get certificate).*\n")
        for r in actionable:
            lines.append(r.explanation + "\n")

    if truly_unknown:
        lines.append(f"## ❓ Need More Information ({len(truly_unknown)} schemes)\n")
        for r in truly_unknown:
            lines.append(r.explanation + "\n")

    if ineligible:
        lines.append(f"## ❌ Not Eligible ({len(ineligible)} schemes)\n")
        for r in ineligible:
            lines.append(r.explanation + "\n")

    # Prerequisite recommendations
    if not profile.has_bank_account:
        lines.append("\n---\n**Recommendation:** Open a PM Jan Dhan Yojana account first — it's the foundation for all DBT schemes.\n")

    return "\n".join(lines)
