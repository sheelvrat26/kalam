from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class PMUY(BaseScheme):
    scheme_id = "pmuy"
    scheme_name = "PM Ujjwala Yojana 2.0"
    documents_required = [
        "Aadhaar card",
        "Ration card or self-declaration (migrants)",
        "Bank account (for DBT subsidy)",
        "Photograph",
    ]

    PRIORITY_CATEGORIES = [
        "sc", "st", "secc_household", "pmay_g_beneficiary",
        "aay_beneficiary", "forest_dweller", "mbc",
        "tea_garden_worker", "river_island_dweller",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_in(profile, "gender", ["female", "other"],
                     "Applicant must be female (or transgender woman)",
                     "LPG connection in the name of adult woman of the household. Expanded to include transgender women.", result)

        if profile.gender == "other":
            self.add_ambiguity(result, "gender", "occupation_subjective",
                               "Transgender women are eligible under Ujjwala 2.0 expansion. TG certificate may be required at enrollment.")

        self.eval_gte(profile, "age", 18,
                      "Must be 18 or older",
                      "Adult women (18+)", result)

        self.eval_eq(profile, "existing_lpg_in_household", False,
                     "No existing LPG connection in household",
                     "No existing LPG connection in the household", result)

        # BPL or priority category — complex OR condition
        bpl = profile.get("bpl_status")
        caste = profile.get("caste_category")
        is_priority = caste in ("sc", "st") if caste else False

        if bpl is True or is_priority:
            from engine.models import RuleEvaluation, RuleResult
            result.add_rule(RuleEvaluation(
                rule_name="Must be BPL or priority category",
                field="bpl_or_priority_category", result=RuleResult.PASS,
                expected="BPL or SC/ST/SECC/PMAY-G/AAY/forest/MBC/tea/river",
                actual=f"bpl={bpl}, caste={caste}",
                source_text="BPL households or priority categories",
                is_hard_disqualifier=True,
            ))
        elif bpl is False and not is_priority:
            from engine.models import RuleEvaluation, RuleResult
            result.add_rule(RuleEvaluation(
                rule_name="Must be BPL or priority category",
                field="bpl_or_priority_category", result=RuleResult.FAIL,
                expected="BPL or SC/ST/SECC/PMAY-G/AAY/forest/MBC/tea/river",
                actual=f"bpl={bpl}, caste={caste}",
                source_text="BPL households or priority categories",
                is_hard_disqualifier=True,
            ))
        else:
            result.missing_fields.append("bpl_or_priority_category")
            from engine.models import RuleEvaluation, RuleResult
            result.add_rule(RuleEvaluation(
                rule_name="Must be BPL or priority category",
                field="bpl_or_priority_category", result=RuleResult.UNKNOWN,
                expected="BPL or SC/ST/SECC/PMAY-G/AAY/forest/MBC/tea/river",
                actual="not provided",
                source_text="BPL households or priority categories",
                is_hard_disqualifier=True,
            ))

        # BPL ambiguity
        if bpl is not None:
            self.add_ambiguity(result, "bpl_status", "bpl_unverified",
                               "No uniform national BPL threshold. Varies by state. What type of ration card do you hold?")
