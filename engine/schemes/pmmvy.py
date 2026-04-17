from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult, RuleEvaluation, RuleResult


class PMMVY(BaseScheme):
    scheme_id = "pmmvy"
    scheme_name = "PM Matru Vandana Yojana"
    documents_required = [
        "Aadhaar card",
        "Bank account (for DBT)",
        "MCP card (Mother and Child Protection)",
        "ANC records (antenatal care)",
        "Birth certificate (after delivery)",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_in(profile, "gender", ["female", "other"],
                     "Applicant must be female (or transgender woman)",
                     "Pregnant and lactating women. Transgender women with pregnancy also eligible.", result)

        self.eval_gte(profile, "age", 18,
                      "Must be 18 or older",
                      "Adult women (18+)", result)

        self.eval_eq(profile, "pregnant_or_lactating", True,
                     "Must be pregnant or lactating",
                     "Must be pregnant or lactating", result)

        self.eval_exclusion(profile, "govt_employee_with_maternity_leave",
                     "Must not be govt employee with paid maternity leave",
                     "Government employees receiving paid maternity leave excluded", result)

        # Category criteria — ANY ONE of many conditions
        self._check_category(profile, result)

        # Ambiguity: income definition
        if profile.annual_income is not None:
            self.add_ambiguity(result, "annual_income", "income_self_declared",
                               "₹8L 'net family income' — 'family' and 'net' undefined. Agricultural income inclusion unclear.")

        self.add_ambiguity(result, "family_definition", "family_definition",
                           "PMMVY family definition unclear — affects income ceiling calculation.")

    def _check_category(self, profile, result):
        # Check if any category criterion is met
        checks = [
            profile.caste_category in ("sc", "st") if profile.caste_category else False,
            (profile.disability_percentage or 0) >= 40,
            profile.ration_card_type in ("BPL", "AAY", "PHH") if profile.ration_card_type else False,
            profile.enrolled_in_pmjay is True,
            profile.has_eshram_card is True,
            profile.enrolled_in_pm_kisan is True,
            profile.has_mgnrega_job_card is True,
            (profile.annual_income or float('inf')) < 800000,
            profile.has_nfsa_ration_card is True,
        ]

        if any(checks):
            result.add_rule(RuleEvaluation(
                rule_name="Must meet at least one category criterion",
                field="meets_category_criteria", result=RuleResult.PASS,
                expected="SC/ST, 40%+ disability, BPL, PMJAY, e-Shram, PM-KISAN, MGNREGA, income<8L, NFSA",
                actual="at least one criterion met",
                source_text="Must meet at least one qualifying category",
                is_hard_disqualifier=True,
            ))
        elif all(v is None or v is False for v in [
            profile.caste_category, profile.disability_percentage,
            profile.ration_card_type, profile.enrolled_in_pmjay,
            profile.has_eshram_card, profile.enrolled_in_pm_kisan,
            profile.has_mgnrega_job_card, profile.annual_income,
            profile.has_nfsa_ration_card,
        ]):
            result.missing_fields.append("meets_category_criteria")
            result.add_rule(RuleEvaluation(
                rule_name="Must meet at least one category criterion",
                field="meets_category_criteria", result=RuleResult.UNKNOWN,
                expected="SC/ST, 40%+ disability, BPL, PMJAY, e-Shram, PM-KISAN, MGNREGA, income<8L, NFSA",
                actual="insufficient data",
                source_text="Must meet at least one qualifying category",
                is_hard_disqualifier=True,
            ))
        else:
            result.add_rule(RuleEvaluation(
                rule_name="Must meet at least one category criterion",
                field="meets_category_criteria", result=RuleResult.FAIL,
                expected="SC/ST, 40%+ disability, BPL, PMJAY, e-Shram, PM-KISAN, MGNREGA, income<8L, NFSA",
                actual="no criterion met",
                source_text="Must meet at least one qualifying category",
                is_hard_disqualifier=True,
            ))
