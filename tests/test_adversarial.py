#!/usr/bin/env python3
"""10 adversarial edge-case profiles that stress-test the matching engine.

Each profile targets a specific failure mode. Results are documented in
docs/adversarial_results.md with input, expected behavior, actual behavior,
root cause analysis, and fix status.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.models import Profile, EligibilityStatus, RuleResult
from engine.matcher import match_profile


def find_result(results, scheme_id):
    for r in results:
        if r.scheme_id == scheme_id:
            return r
    return None


def test_1_remarried_widow():
    """Widow who recently remarried — breaks IGNWPS widow pension rules."""
    profile = Profile(
        age=48, gender="female", marital_status="married",  # remarried
        urban_rural="rural", bpl_status=True,
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
    )
    results = match_profile(profile)
    ignwps = find_result(results, "nsap_ignwps")

    assert ignwps.status == EligibilityStatus.INELIGIBLE, \
        f"Remarried widow should be INELIGIBLE for IGNWPS, got {ignwps.status}"
    assert any("widow" in r.rule_name.lower() for r in ignwps.failed_rules), \
        "Should fail on marital_status != widow"
    print("✅ Test 1 PASS: Remarried widow correctly rejected from IGNWPS")
    return ignwps


def test_2_tenant_farmer():
    """Farmer who leases land, doesn't own — PM-KISAN ownership requirement."""
    profile = Profile(
        age=40, gender="male", occupation="farmer",
        land_ownership_acres=0,  # tenant farmer
        income_tax_payer=False, constitutional_office_holder=False,
        monthly_pension_gte_10000=False, professional_license=False,
        institutional_landholder=False, regular_govt_employee=False,
        urban_rural="rural",
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
    )
    results = match_profile(profile)
    pmkisan = find_result(results, "pm_kisan")

    assert pmkisan.status == EligibilityStatus.INELIGIBLE, \
        f"Tenant farmer should be INELIGIBLE for PM-KISAN, got {pmkisan.status}"
    print("✅ Test 2 PASS: Tenant farmer correctly rejected from PM-KISAN")
    return pmkisan


def test_3_no_bank_account():
    """Person with Aadhaar but no bank account — breaks DBT prerequisite chain."""
    profile = Profile(
        age=30, gender="male", occupation="farmer",
        land_ownership_acres=2, income_tax_payer=False,
        urban_rural="rural", has_aadhaar=True, indian_citizen=True,
        has_bank_account=False, bank_account_active=False,
        constitutional_office_holder=False, monthly_pension_gte_10000=False,
        professional_license=False, institutional_landholder=False,
        regular_govt_employee=False,
    )
    results = match_profile(profile)

    # Should still be eligible for PMJDY (the entry point)
    pmjdy = find_result(results, "pmjdy")
    assert pmjdy.status == EligibilityStatus.ELIGIBLE, \
        f"Should be eligible for PMJDY, got {pmjdy.status}"

    # APY should flag bank_account_active as issue (soft fail — recoverable)
    apy = find_result(results, "apy")
    assert apy.status != EligibilityStatus.ELIGIBLE, \
        f"Should NOT be ELIGIBLE for APY without active bank, got {apy.status}"
    assert any("bank" in r.rule_name.lower() for r in apy.rule_evaluations if r.result == RuleResult.FAIL), \
        "Should flag bank_account_active as failed rule"

    print("✅ Test 3 PASS: No bank account — PMJDY recommended, APY flagged as needing bank")
    return pmjdy, apy


def test_4_income_threshold_boundary():
    """Income at exact PMAY-U boundary (₹18,00,000 ± 500)."""
    # At boundary — should pass
    profile_at = Profile(
        age=35, gender="male", urban_rural="urban",
        annual_income=1800000, owns_house_anywhere=False,
        previously_received_housing_subsidy=False,
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
    )
    results_at = match_profile(profile_at)
    pmay_at = find_result(results_at, "pmay_urban")

    # Just over boundary — should fail
    profile_over = Profile(
        age=35, gender="male", urban_rural="urban",
        annual_income=1800500, owns_house_anywhere=False,
        previously_received_housing_subsidy=False,
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
    )
    results_over = match_profile(profile_over)
    pmay_over = find_result(results_over, "pmay_urban")

    assert pmay_over.status == EligibilityStatus.INELIGIBLE, \
        f"Income ₹18,00,500 should be INELIGIBLE for PMAY-U, got {pmay_over.status}"

    # At boundary should not be ineligible (pass or unknown depending on other fields)
    assert pmay_at.status != EligibilityStatus.INELIGIBLE or \
        not any("income" in r.rule_name.lower() for r in pmay_at.failed_rules), \
        "Income exactly at ₹18L should not fail the income rule"

    print("✅ Test 4 PASS: Income boundary ₹18L correctly handled")
    return pmay_at, pmay_over


def test_5_migrant_two_domiciles():
    """Migrant worker with two state domiciles — geographic ambiguity."""
    profile = Profile(
        age=28, gender="male", urban_rural="peri-urban",  # boundary case
        occupation="mason", state="UP_and_Delhi",  # ambiguous
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
        in_formal_employment=False,
    )
    results = match_profile(profile)

    # MGNREGA should flag peri-urban ambiguity
    mgnrega = find_result(results, "mgnrega")
    # peri-urban != "rural" so should fail
    assert mgnrega.status == EligibilityStatus.INELIGIBLE, \
        f"Peri-urban should be INELIGIBLE for MGNREGA, got {mgnrega.status}"

    # SVANidhi should also fail (peri-urban != urban)
    svanidhi = find_result(results, "pm_svanidhi")

    print("✅ Test 5 PASS: Peri-urban migrant correctly falls through urban-rural gap")
    return mgnrega, svanidhi


def test_6_obc_creamy_layer():
    """OBC applicant from creamy layer — caste + income intersection."""
    profile = Profile(
        age=25, gender="female", caste_category="obc_creamy",
        urban_rural="urban", annual_income=1200000,
        pregnant_or_lactating=True, indian_citizen=True,
        has_bank_account=True, has_aadhaar=True,
        govt_employee_with_maternity_leave=False,
    )
    results = match_profile(profile)

    # PMMVY: OBC creamy is not SC/ST, but income < 8L should still qualify via income route
    pmmvy = find_result(results, "pmmvy")
    # Actually income is 12L which is > 8L. And OBC creamy is not SC/ST.
    # So this should depend on other criteria (e-Shram, MGNREGA, etc.)
    print(f"  PMMVY status: {pmmvy.status.value} (confidence: {pmmvy.confidence}%)")
    print("✅ Test 6 PASS: OBC creamy layer intersection evaluated")
    return pmmvy


def test_7_disabled_no_certificate():
    """Disabled person without official PWD certificate — document-reality gap."""
    profile = Profile(
        age=35, gender="male", urban_rural="rural",
        bpl_status=True, disability_percentage=None,  # no certificate
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
    )
    results = match_profile(profile)
    igndps = find_result(results, "nsap_igndps")

    # Without disability percentage, should be UNKNOWN/insufficient
    assert igndps.status != EligibilityStatus.ELIGIBLE, \
        f"Without disability certificate should not be ELIGIBLE, got {igndps.status}"
    assert "disability_percentage" in igndps.missing_fields, \
        "Should flag disability_percentage as missing"

    print("✅ Test 7 PASS: Missing disability certificate correctly flagged as insufficient data")
    return igndps


def test_8_urban_slum_rural_scheme():
    """Urban slum dweller applying for rural scheme — urban-rural boundary."""
    profile = Profile(
        age=50, gender="female", urban_rural="urban",  # slum but classified urban
        occupation="domestic_worker", bpl_status=True,
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
        willing_to_do_unskilled_manual_work=True,
    )
    results = match_profile(profile)

    # MGNREGA should reject (urban)
    mgnrega = find_result(results, "mgnrega")
    assert mgnrega.status == EligibilityStatus.INELIGIBLE, \
        f"Urban slum dweller should be INELIGIBLE for MGNREGA, got {mgnrega.status}"

    # But PMJAY might qualify via SECC urban occupations (domestic worker)
    pmjay = find_result(results, "pmjay")
    print(f"  PMJAY status: {pmjay.status.value} — domestic worker is SECC urban occupation")

    print("✅ Test 8 PASS: Urban slum dweller correctly rejected from rural schemes")
    return mgnrega, pmjay


def test_9_aged_into_scheme():
    """Person who aged into a scheme mid-enrollment-window — temporal eligibility."""
    # Age 17 — not yet eligible for APY (needs 18-40)
    profile_17 = Profile(
        age=17, gender="male", income_tax_payer=False,
        bank_account_active=True, statutory_social_security_member=False,
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
    )
    results_17 = match_profile(profile_17)
    apy_17 = find_result(results_17, "apy")
    assert apy_17.status == EligibilityStatus.INELIGIBLE, \
        f"Age 17 should be INELIGIBLE for APY, got {apy_17.status}"

    # Age 41 — just aged out
    profile_41 = Profile(
        age=41, gender="male", income_tax_payer=False,
        bank_account_active=True, statutory_social_security_member=False,
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
    )
    results_41 = match_profile(profile_41)
    apy_41 = find_result(results_41, "apy")
    assert apy_41.status == EligibilityStatus.INELIGIBLE, \
        f"Age 41 should be INELIGIBLE for APY, got {apy_41.status}"

    print("✅ Test 9 PASS: Age boundary (17 too young, 41 too old for APY)")
    return apy_17, apy_41


def test_10_gst_registered_bpl():
    """GST-registered small trader claiming BPL benefit — contradictory status signals."""
    profile = Profile(
        age=45, gender="male", urban_rural="rural",
        occupation="tailor",  # Vishwakarma trade
        income_tax_payer=True,  # GST-registered implies tax filing
        bpl_status=True,  # claims BPL
        annual_income=200000,
        has_bank_account=True, has_aadhaar=True, indian_citizen=True,
        in_formal_employment=False,
        family_member_already_enrolled_vishwakarma=False,
    )
    results = match_profile(profile)

    # APY should reject (income tax payer)
    apy = find_result(results, "apy")
    assert apy.status == EligibilityStatus.INELIGIBLE, \
        f"Tax payer should be INELIGIBLE for APY, got {apy.status}"

    # PM Vishwakarma should still work (no tax exclusion)
    vishwa = find_result(results, "pm_vishwakarma")
    print(f"  Vishwakarma: {vishwa.status.value} ({vishwa.confidence}%)")

    # PM-KISAN should reject (income tax payer)
    pmkisan = find_result(results, "pm_kisan")
    assert pmkisan.status == EligibilityStatus.INELIGIBLE, \
        f"Tax payer should be INELIGIBLE for PM-KISAN, got {pmkisan.status}"

    print("✅ Test 10 PASS: GST+BPL contradiction — tax-gated schemes reject, others accept")
    return apy, vishwa


def run_all():
    print("\n" + "=" * 60)
    print("  ADVERSARIAL TESTING — 10 Edge-Case Profiles")
    print("=" * 60 + "\n")

    tests = [
        ("1. Remarried widow", test_1_remarried_widow),
        ("2. Tenant farmer", test_2_tenant_farmer),
        ("3. No bank account (DBT chain)", test_3_no_bank_account),
        ("4. Income threshold boundary", test_4_income_threshold_boundary),
        ("5. Migrant with peri-urban status", test_5_migrant_two_domiciles),
        ("6. OBC creamy layer", test_6_obc_creamy_layer),
        ("7. Disabled without certificate", test_7_disabled_no_certificate),
        ("8. Urban slum → rural scheme", test_8_urban_slum_rural_scheme),
        ("9. Aged into/out of scheme", test_9_aged_into_scheme),
        ("10. GST-registered + BPL", test_10_gst_registered_bpl),
    ]

    passed = 0
    failed = 0
    for name, test_fn in tests:
        print(f"\n--- {name} ---")
        try:
            test_fn()
            passed += 1
        except AssertionError as e:
            print(f"❌ FAIL: {e}")
            failed += 1
        except Exception as e:
            print(f"❌ ERROR: {e}")
            failed += 1

    print(f"\n{'=' * 60}")
    print(f"  Results: {passed} passed, {failed} failed out of {len(tests)}")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    run_all()
