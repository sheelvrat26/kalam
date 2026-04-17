#!/usr/bin/env python3
"""Unit tests for the core rule engine."""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.models import Profile, EligibilityStatus, RuleResult
from engine.matcher import match_profile
from engine.confidence import compute_confidence


def find_result(results, scheme_id):
    for r in results:
        if r.scheme_id == scheme_id:
            return r
    return None


def test_full_profile_farmer():
    """Fully populated farmer profile — should match PM-KISAN, MGNREGA, PMJDY, PMSBY."""
    p = Profile(
        age=35, gender="male", occupation="farmer", urban_rural="rural",
        land_ownership_acres=3, income_tax_payer=False,
        constitutional_office_holder=False, monthly_pension_gte_10000=False,
        professional_license=False, institutional_landholder=False,
        regular_govt_employee=False, has_bank_account=True,
        bank_account_active=True, has_aadhaar=True, indian_citizen=True,
        aadhaar_linked_to_bank=True, willing_to_do_unskilled_manual_work=True,
    )
    results = match_profile(p)
    eligible = [r for r in results if r.status == EligibilityStatus.ELIGIBLE]
    eligible_ids = {r.scheme_id for r in eligible}

    assert "pm_kisan" in eligible_ids, "Farmer should be eligible for PM-KISAN"
    assert "mgnrega" in eligible_ids, "Rural adult should be eligible for MGNREGA"
    assert "pmjdy" in eligible_ids, "Any citizen should be eligible for PMJDY"
    assert "pmsby" in eligible_ids, "Adult with bank account should be eligible for PMSBY"
    assert "pmjjby" in eligible_ids, "Adult with linked bank should be eligible for PMJJBY"
    print(f"✅ Full farmer profile: {len(eligible)} schemes eligible")


def test_empty_profile():
    """Empty profile — everything should be insufficient or unknown."""
    p = Profile()
    results = match_profile(p)
    eligible = [r for r in results if r.status == EligibilityStatus.ELIGIBLE]
    assert len(eligible) == 0, f"Empty profile should have 0 eligible schemes, got {len(eligible)}"
    print("✅ Empty profile: 0 eligible schemes (correct)")


def test_confidence_scores():
    """Verify confidence scoring logic."""
    p = Profile(
        age=45, gender="female", urban_rural="rural",
        marital_status="widow", bpl_status=True,
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
    )
    results = match_profile(p)
    ignwps = find_result(results, "nsap_ignwps")

    assert ignwps is not None
    assert ignwps.confidence > 0, "Widow with BPL should have some confidence"
    assert len(ignwps.ambiguous_fields) > 0, "BPL ambiguity should be flagged"
    print(f"✅ Confidence scoring: IGNWPS = {ignwps.confidence}% with {len(ignwps.ambiguous_fields)} ambiguities")


def test_hard_disqualifier():
    """Hard disqualifier should instantly set confidence to 0."""
    p = Profile(
        age=45, gender="male", occupation="farmer",
        land_ownership_acres=5, income_tax_payer=True,  # disqualifier
        constitutional_office_holder=False, monthly_pension_gte_10000=False,
        professional_license=False, institutional_landholder=False,
        regular_govt_employee=False, urban_rural="rural",
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
    )
    results = match_profile(p)
    pmkisan = find_result(results, "pm_kisan")

    assert pmkisan.status == EligibilityStatus.INELIGIBLE
    assert pmkisan.confidence == 0
    assert pmkisan.disqualification_reason != ""
    print("✅ Hard disqualifier: income tax payer correctly zeroes PM-KISAN")


def test_pmjay_or_logic():
    """PMJAY has OR logic: SECC eligible OR age >= 70."""
    # Case 1: Not SECC, but age 72
    p1 = Profile(age=72, secc_2011_eligible=False, indian_citizen=True, has_aadhaar=True)
    r1 = match_profile(p1)
    pmjay1 = find_result(r1, "pmjay")
    # Should not be ineligible — 70+ path should save it
    assert pmjay1.status != EligibilityStatus.INELIGIBLE, \
        f"72-year-old should not be INELIGIBLE for PMJAY via age path, got {pmjay1.status}"

    # Case 2: SECC eligible, age 30
    p2 = Profile(age=30, secc_2011_eligible=True, indian_citizen=True, has_aadhaar=True)
    r2 = match_profile(p2)
    pmjay2 = find_result(r2, "pmjay")
    assert pmjay2.status != EligibilityStatus.INELIGIBLE, \
        f"SECC-eligible person should not be INELIGIBLE for PMJAY, got {pmjay2.status}"

    print("✅ PMJAY OR logic: both paths work independently")


def test_all_18_schemes_evaluated():
    """Ensure all 18 schemes are evaluated for any profile."""
    p = Profile(age=30, indian_citizen=True)
    results = match_profile(p)
    assert len(results) == 18, f"Expected 18 scheme results, got {len(results)}"
    print("✅ All 18 schemes evaluated")


def run_all():
    print("\n" + "=" * 60)
    print("  UNIT TESTS — Rule Engine")
    print("=" * 60 + "\n")

    tests = [
        test_full_profile_farmer,
        test_empty_profile,
        test_confidence_scores,
        test_hard_disqualifier,
        test_pmjay_or_logic,
        test_all_18_schemes_evaluated,
    ]

    passed = 0
    for t in tests:
        try:
            t()
            passed += 1
        except Exception as e:
            print(f"❌ {t.__name__}: {e}")

    print(f"\n{passed}/{len(tests)} tests passed\n")


if __name__ == "__main__":
    run_all()
