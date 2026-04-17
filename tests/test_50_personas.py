"""
50 Adversarial Persona Test Suite
Run: cd kalam && python -m tests.test_50_personas
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.models import Profile, EligibilityStatus
from engine.matcher import match_profile


def run(label, profile, expected_eligible=None, expected_likely=None,
        expected_ineligible=None, expected_insufficient=None, notes=None):
    results = match_profile(profile)
    eligible = [r for r in results if r.status == EligibilityStatus.ELIGIBLE]
    likely = [r for r in results if r.status == EligibilityStatus.LIKELY_ELIGIBLE]
    insuff = [r for r in results if r.status == EligibilityStatus.INSUFFICIENT_DATA]
    inelig = [r for r in results if r.status == EligibilityStatus.INELIGIBLE]

    print(f"\n{'='*70}")
    print(f"  {label}")
    print(f"{'='*70}")
    print(f"  ELIGIBLE ({len(eligible)}): {[r.scheme_name for r in eligible]}")
    print(f"  LIKELY   ({len(likely)}):   {[r.scheme_name for r in likely]}")
    print(f"  INSUFF   ({len(insuff)}):   {[r.scheme_name for r in insuff]}")
    print(f"  INELIG   ({len(inelig)}):   {[r.scheme_name for r in inelig]}")

    issues = []
    if expected_eligible:
        for s in expected_eligible:
            if s not in [r.scheme_name for r in eligible]:
                issues.append(f"  MISS: {s} should be ELIGIBLE")
    if expected_likely:
        for s in expected_likely:
            if s not in [r.scheme_name for r in likely]:
                issues.append(f"  MISS: {s} should be LIKELY_ELIGIBLE")
    if expected_ineligible:
        for s in expected_ineligible:
            if s not in [r.scheme_name for r in inelig]:
                issues.append(f"  MISS: {s} should be INELIGIBLE")
    if expected_insufficient:
        for s in expected_insufficient:
            if s not in [r.scheme_name for r in insuff]:
                issues.append(f"  MISS: {s} should be INSUFFICIENT_DATA")

    if issues:
        print(f"\n  *** ISSUES ***")
        for i in issues:
            print(f"  {i}")
    if notes:
        print(f"  NOTES: {notes}")

    return {
        "label": label, "eligible": [r.scheme_name for r in eligible],
        "likely": [r.scheme_name for r in likely],
        "insufficient": [r.scheme_name for r in insuff],
        "ineligible": [r.scheme_name for r in inelig],
        "issues": issues, "results": results,
    }


all_results = []

# A1: Transgender Woman
all_results.append(run("A1: Transgender Woman", Profile(
    gender="other", urban_rural="urban", state="Maharashtra",
    annual_income=0, bpl_status=True, has_aadhaar=True, income_tax_payer=False,
)))

# A2: Elderly Tribal Woman
all_results.append(run("A2: Elderly Tribal Woman", Profile(
    gender="female", age=73, urban_rural="rural", state="Madhya Pradesh",
    caste_category="st", annual_income=0, has_aadhaar=True, income_tax_payer=False,
)))

# A3: Intersex Person
all_results.append(run("A3: Intersex Person", Profile(
    gender="other", age=23, urban_rural="rural", state="Bihar",
    bpl_status=True, annual_income=0, income_tax_payer=False,
    has_aadhaar=True, willing_to_do_unskilled_manual_work=True,
)))

# A4: Disability 35%
all_results.append(run("A4: Disability 35%", Profile(
    age=38, gender="male", disability_percentage=35,
    bpl_status=True, annual_income=0, income_tax_payer=False, has_aadhaar=True,
), expected_ineligible=["NSAP - Disability Pension (IGNDPS)"]))

# A5: Banjara Nomad
all_results.append(run("A5: Banjara Nomad", Profile(
    age=42, gender="male", occupation="basket_mat_broom_maker",
    annual_income=42000, income_tax_payer=False,
    has_bank_account=True, bank_account_active=True, has_aadhaar=True,
    in_formal_employment=False, family_member_already_enrolled_vishwakarma=False,
)))

# A6: Re-Widowed
all_results.append(run("A6: Re-Widowed", Profile(
    age=52, gender="female", marital_status="widow",
    urban_rural="rural", state="Uttar Pradesh", bpl_status=True, income_tax_payer=False,
)))

# A7: Orphaned Girl + Grandfather
all_results.append(run("A7: Orphaned Girl", Profile(
    child_gender="female", child_age=8,
    age=64, gender="male", urban_rural="rural", state="Jharkhand",
    willing_to_do_unskilled_manual_work=True, income_tax_payer=False,
)))

# A8: OBC Male for Wife's PMMVY
all_results.append(run("A8: OBC Male for PMMVY", Profile(
    age=29, gender="male", occupation="tailor", annual_income=270000,
    income_tax_payer=False, land_ownership_acres=1.0, caste_category="obc",
    in_formal_employment=False, family_member_already_enrolled_vishwakarma=False,
    has_bank_account=True, bank_account_active=True,
), expected_ineligible=["PM Matru Vandana Yojana"]))

# A9: APY Boundary (40)
all_results.append(run("A9: APY Boundary 40", Profile(
    age=40, gender="male", income_tax_payer=False,
    has_bank_account=True, bank_account_active=True, has_aadhaar=True,
    aadhaar_linked_to_bank=True, statutory_social_security_member=False,
)))

# A10: Abandoned Elderly
all_results.append(run("A10: Abandoned Elderly", Profile(
    age=68, gender="male", urban_rural="rural",
    has_aadhaar=True, income_tax_payer=False, annual_income=0,
)))

# B1: Crop-Failed Farmer
all_results.append(run("B1: Crop-Failed Farmer", Profile(
    occupation="farmer", land_ownership_acres=2.0, annual_income=0,
    income_tax_payer=None,
), expected_likely=["PM Kisan Samman Nidhi"]))

# B2: Cash-Rich Veggie Seller
all_results.append(run("B2: Cash-Rich Veggie Seller", Profile(
    occupation="street_vendor", urban_rural="urban",
    annual_income=270000, bpl_status=True, has_vending_credential=None,
    income_tax_payer=False,
)))

# B3: Joint Family Income Trap
all_results.append(run("B3: Joint Family", Profile(
    age=30, gender="male", urban_rural="urban",
    annual_income=144000, owns_house_anywhere=None,
    previously_received_housing_subsidy=False, income_tax_payer=False,
)))

# B4: Seasonal Sugarcane Cutter
all_results.append(run("B4: Sugarcane Cutter", Profile(
    urban_rural="rural", state="Uttar Pradesh",
    annual_income=80000, income_tax_payer=False,
    willing_to_do_unskilled_manual_work=True,
)))

# B5: GST Tailor
all_results.append(run("B5: GST Tailor", Profile(
    occupation="tailor", annual_income=108000, income_tax_payer=False,
    bpl_status=True, in_formal_employment=False,
    family_member_already_enrolled_vishwakarma=False,
)))

# B6: Widow on Pension
all_results.append(run("B6: Widow on Pension", Profile(
    gender="female", marital_status="widow",
    annual_income=14400, bpl_status=True, income_tax_payer=False, has_aadhaar=True,
)))

# B7: Income Crosser
all_results.append(run("B7: Income Crosser", Profile(
    annual_income=270000, urban_rural="urban", income_tax_payer=False,
)))

# B8: Revenue-Profit Confuser
all_results.append(run("B8: Revenue-Profit", Profile(
    occupation="shop_owner", annual_income=150000,
    urban_rural="urban", income_tax_payer=False,
)))

# B9: e-Shram PMMVY
all_results.append(run("B9: e-Shram PMMVY", Profile(
    gender="female", age=28, pregnant_or_lactating=True,
    has_eshram_card=True, annual_income=700000,
    govt_employee_with_maternity_leave=False, income_tax_payer=False,
), expected_eligible=["PM Matru Vandana Yojana"]))

# B10: Senior 72 — PMJAY 70+
all_results.append(run("B10: Senior 72", Profile(
    age=72, gender="male", annual_income=54000,
    has_aadhaar=True, has_bank_account=True, bank_account_active=True,
    income_tax_payer=False, aadhaar_linked_to_bank=True,
    statutory_social_security_member=False,
), expected_eligible=["Ayushman Bharat (PMJAY)"]))

# C1: Tribal FRA Pending
all_results.append(run("C1: Tribal FRA", Profile(
    occupation="farmer", land_ownership_acres=None,
    caste_category="st", urban_rural="rural", income_tax_payer=False,
), expected_likely=["PM Kisan Samman Nidhi"]))

# C2: Unauthorized Colony
all_results.append(run("C2: Unauthorized Colony", Profile(
    gender="female", urban_rural="urban", state="Delhi",
    owns_house_anywhere=False, secc_2011_eligible=None, income_tax_payer=False,
)))

# C3: Rural Resident Urban Worker
all_results.append(run("C3: Rural Resident", Profile(
    urban_rural="rural", state="Haryana",
    willing_to_do_unskilled_manual_work=True, income_tax_payer=False,
)))

# C4: No Mutation After Death
all_results.append(run("C4: No Mutation", Profile(
    occupation="farmer", land_ownership_acres=0,
    urban_rural="rural", state="Uttar Pradesh", income_tax_payer=False,
), expected_ineligible=["PM Kisan Samman Nidhi"]))

# C5: Flood-Displaced
all_results.append(run("C5: Flood-Displaced", Profile(
    urban_rural="rural", state="Bihar",
    secc_2011_eligible=True, land_ownership_acres=1.0,
    owns_house_anywhere=False, income_tax_payer=False,
)))

# C6: Cross-State Domicile
all_results.append(run("C6: Cross-State", Profile(
    urban_rural="urban", state="Maharashtra",
    owns_house_anywhere=None, annual_income=200000,
    previously_received_housing_subsidy=False, income_tax_payer=False,
)))

# C7: Homeless No Docs
all_results.append(run("C7: Homeless", Profile(
    age=64, gender="male", urban_rural="urban", state="Delhi",
    annual_income=0, has_aadhaar=False, has_bank_account=False,
    income_tax_payer=False,
)))

# C8: Reclassified Rural→Urban
all_results.append(run("C8: Reclassified", Profile(
    occupation="farmer", land_ownership_acres=2.0,
    urban_rural="urban", state="Maharashtra", income_tax_payer=False,
), expected_ineligible=["MGNREGA"]))

# C9: Tenant Farmer
all_results.append(run("C9: Tenant Farmer", Profile(
    occupation="farmer", land_ownership_acres=0,
    urban_rural="rural", willing_to_do_unskilled_manual_work=True,
    income_tax_payer=False,
), expected_ineligible=["PM Kisan Samman Nidhi"]))

# C10: Agri Land + Kachha House
all_results.append(run("C10: Agri + Kachha", Profile(
    occupation="farmer", land_ownership_acres=1.25,
    urban_rural="rural", state="Rajasthan",
    enrolled_in_pm_kisan=True, income_tax_payer=False,
)))

# D1: Name Mismatch
all_results.append(run("D1: Name Mismatch", Profile(
    occupation="farmer", land_ownership_acres=1.5,
    urban_rural="rural", state="Bihar",
    enrolled_in_pm_kisan=True, has_aadhaar=True, has_bank_account=True,
    income_tax_payer=False,
)))

# D2: Divorced Woman
all_results.append(run("D2: Divorced Woman", Profile(
    gender="female", marital_status="divorced",
    child_gender="female", child_age=6,
    urban_rural="rural", state="Rajasthan",
    annual_income=0, bpl_status=True,
    has_aadhaar=True, has_bank_account=False,
    existing_lpg_in_household=False, income_tax_payer=False,
)))

# D3: Interstate Migrant
all_results.append(run("D3: Migrant PMJAY", Profile(
    gender="male", urban_rural="urban", state="Maharashtra",
    occupation="construction_worker", secc_2011_eligible=True,
    has_aadhaar=True, income_tax_payer=False,
), expected_eligible=["Ayushman Bharat (PMJAY)"]))

# D4: Wrong DOB
all_results.append(run("D4: Wrong DOB", Profile(
    age=68, gender="female", marital_status="widow",
    urban_rural="rural", state="Bihar",
    bpl_status=True, income_tax_payer=False,
)))

# D5: Flood — Aadhaar Only
all_results.append(run("D5: Flood Aadhaar Only", Profile(
    gender="female", urban_rural="rural", state="Assam",
    has_aadhaar=True, has_bank_account=False, income_tax_payer=False,
)))

# D6: 4 Names — Pregnant
all_results.append(run("D6: 4 Names Pregnant", Profile(
    gender="female", age=32, pregnant_or_lactating=True,
    urban_rural="rural", state="Uttar Pradesh",
    annual_income=60000, bpl_status=True,
    has_nfsa_ration_card=True,
    govt_employee_with_maternity_leave=False, income_tax_payer=False,
), expected_eligible=["PM Matru Vandana Yojana"]))

# D7: Factory Accident No UDID
all_results.append(run("D7: No UDID", Profile(
    age=28, gender="male", urban_rural="rural", state="Maharashtra",
    bpl_status=True, disability_percentage=None,
    willing_to_do_unskilled_manual_work=True, income_tax_payer=False,
), expected_insufficient=["NSAP - Disability Pension (IGNDPS)"]))

# D8: Elderly Panchayat Letter
all_results.append(run("D8: Elderly Panchayat", Profile(
    age=78, gender="female", marital_status="widow",
    urban_rural="rural", state="Rajasthan",
    bpl_status=True, has_aadhaar=False, has_bank_account=False,
    income_tax_payer=False,
)))

# D9: Frozen Bank
all_results.append(run("D9: Frozen Bank", Profile(
    age=26, gender="male", urban_rural="urban", state="Punjab",
    has_bank_account=True, bank_account_active=False,
    has_aadhaar=True, income_tax_payer=False,
    statutory_social_security_member=None,
)))

# D10: Just Turned 18
all_results.append(run("D10: Just 18", Profile(
    age=18, gender="male", urban_rural="rural", state="Jharkhand",
    has_aadhaar=True, has_bank_account=False,
    bpl_status=True, annual_income=0,
    willing_to_do_unskilled_manual_work=True, income_tax_payer=False,
)))

# E1: Barber-Farmer
all_results.append(run("E1: Barber-Farmer", Profile(
    occupation="barber", land_ownership_acres=0.8,
    urban_rural="rural", state="Bihar", income_tax_payer=False,
    in_formal_employment=False, family_member_already_enrolled_vishwakarma=False,
)))

# E2: Home Tea-Stall
all_results.append(run("E2: Home Tea-Stall", Profile(
    gender="female", urban_rural="urban", state="Madhya Pradesh",
    occupation="street_vendor", has_vending_credential=False,
    annual_income=0, bpl_status=True, income_tax_payer=False,
)))

# E3: Construction Migrant
all_results.append(run("E3: Construction Migrant", Profile(
    urban_rural="rural", state="Jharkhand",
    occupation="construction_worker",
    willing_to_do_unskilled_manual_work=True, income_tax_payer=False,
)))

# E4: Auto Driver + Vendor
all_results.append(run("E4: Auto+Vendor", Profile(
    age=35, gender="male", urban_rural="urban", state="Telangana",
    occupation="street_vendor", annual_income=216000, caste_category="sc",
    income_tax_payer=False, has_bank_account=True, bank_account_active=True,
    has_vending_credential=None, statutory_social_security_member=False,
)))

# E5: Laid-Off + EPFO Ghost
all_results.append(run("E5: Laid-Off EPFO", Profile(
    age=28, gender="male", urban_rural="urban", state="Uttar Pradesh",
    occupation="tailor", annual_income=66000, income_tax_payer=False,
    statutory_social_security_member=None,
    in_formal_employment=False, family_member_already_enrolled_vishwakarma=False,
    has_bank_account=True, bank_account_active=True,
)))

# E6: Potter on Amazon
all_results.append(run("E6: Potter Amazon", Profile(
    occupation="potter", annual_income=150000, income_tax_payer=False,
    in_formal_employment=False, family_member_already_enrolled_vishwakarma=False,
)))

# E7: Govt Widow Non-BPL
all_results.append(run("E7: Govt Widow", Profile(
    age=62, gender="female", marital_status="widow",
    bpl_status=False, secc_2011_eligible=False,
    income_tax_payer=False, has_aadhaar=True, has_bank_account=True,
), expected_ineligible=["NSAP - Old Age Pension (IGNOAPS)"]))

# E8: Swiggy Delivery
all_results.append(run("E8: Swiggy Delivery", Profile(
    age=24, gender="male", urban_rural="urban",
    annual_income=174000, income_tax_payer=False,
    statutory_social_security_member=None,
    has_bank_account=True, bank_account_active=True, aadhaar_linked_to_bank=True,
)))

# E9: Bidi Worker Family
all_results.append(run("E9: Bidi Worker", Profile(
    gender="male", urban_rural="urban", state="Uttar Pradesh",
    occupation="bidi_roller", annual_income=54000,
    caste_category="sc", bpl_status=True, income_tax_payer=False,
    out_of_school_child=True,
)))

# E10: SHG Member
all_results.append(run("E10: SHG Member", Profile(
    gender="female", urban_rural="rural", state="Bihar",
    occupation="anganwadi_helper", land_ownership_acres=0,
    caste_category="sc", ration_card_type="APL",
    pregnant_or_lactating=True, has_eshram_card=False,
    enrolled_in_pm_kisan=False, has_mgnrega_job_card=False,
    enrolled_in_pmjay=False, has_nfsa_ration_card=False,
    annual_income=None, govt_employee_with_maternity_leave=False,
    income_tax_payer=False,
)))

# ── Summary ──
print("\n\n" + "="*70)
print("  SUMMARY")
print("="*70)
total_issues = sum(len(r["issues"]) for r in all_results)
total_eligible = sum(len(r["eligible"]) for r in all_results)
total_likely = sum(len(r["likely"]) for r in all_results)
total_insuff = sum(len(r["insufficient"]) for r in all_results)
total_inelig = sum(len(r["ineligible"]) for r in all_results)
print(f"\n  Total personas: {len(all_results)}")
print(f"  Scheme matches: ELIGIBLE={total_eligible}, LIKELY={total_likely}, INSUFF={total_insuff}, INELIG={total_inelig}")
print(f"  Issues flagged: {total_issues}")
if total_issues > 0:
    print(f"\n  PERSONAS WITH ISSUES:")
    for r in all_results:
        if r["issues"]:
            print(f"    {r['label']}:")
            for i in r["issues"]:
                print(f"      {i}")
