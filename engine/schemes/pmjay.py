from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult, RuleEvaluation, RuleResult


class PMJAY(BaseScheme):
    scheme_id = "pmjay"
    scheme_name = "Ayushman Bharat (PMJAY)"
    documents_required = [
        "Aadhaar card",
        "Ration card (for SECC identification)",
        "Mobile number",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        # PMJAY has OR logic: SECC eligible OR age >= 70
        # We emit a single combined rule to avoid the confidence scorer
        # treating individual OR-branch failures as disqualifications.
        secc = profile.get("secc_2011_eligible")
        age = profile.get("age")

        secc_pass = secc is True
        age_pass = age is not None and age >= 70

        if secc_pass or age_pass:
            path = "SECC 2011" if secc_pass else "Age 70+ expansion"
            result.add_rule(RuleEvaluation(
                rule_name="SECC 2011 eligible OR age 70+",
                field="secc_or_age70", result=RuleResult.PASS,
                expected="SECC deprivation criteria met OR age >= 70",
                actual=f"Qualified via: {path}",
                source_text="SECC 2011 deprivation criteria (Rural D1-D7, Urban 11 occupations) OR age 70+ (2024 expansion).",
                is_hard_disqualifier=True,
            ))
            if age_pass and not secc_pass:
                self.add_ambiguity(result, "age", "scheme_version_unclear",
                                   "70+ expansion added in 2024 — 'regardless of economic status'. Literal reading includes all income levels.")
        elif secc is False and (age is not None and age < 70):
            result.add_rule(RuleEvaluation(
                rule_name="SECC 2011 eligible OR age 70+",
                field="secc_or_age70", result=RuleResult.FAIL,
                expected="SECC deprivation criteria met OR age >= 70",
                actual=f"SECC={secc}, age={age}",
                source_text="SECC 2011 deprivation criteria (Rural D1-D7, Urban 11 occupations) OR age 70+ (2024 expansion).",
                is_hard_disqualifier=True,
            ))
        else:
            # At least one path is unknown
            if secc is None:
                result.missing_fields.append("secc_2011_eligible")
            if age is None:
                result.missing_fields.append("age")
            result.add_rule(RuleEvaluation(
                rule_name="SECC 2011 eligible OR age 70+",
                field="secc_or_age70", result=RuleResult.UNKNOWN,
                expected="SECC deprivation criteria met OR age >= 70",
                actual=f"SECC={secc}, age={age}",
                source_text="SECC 2011 deprivation criteria (Rural D1-D7, Urban 11 occupations) OR age 70+ (2024 expansion).",
                is_hard_disqualifier=True,
            ))

        # SECC staleness ambiguity
        if secc is None:
            self.add_ambiguity(result, "secc_2011_eligible", "secc_unknown",
                               "SECC 2011 data is 15+ years old. Check your name at mera.pmjay.gov.in. Families that escaped poverty post-2011 may still be listed.")
