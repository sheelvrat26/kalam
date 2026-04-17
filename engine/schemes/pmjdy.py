from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class PMJDY(BaseScheme):
    scheme_id = "pmjdy"
    scheme_name = "PM Jan Dhan Yojana"
    documents_required = [
        "Aadhaar (preferred; alternatives: Voter ID, driving license, PAN, passport, NREGA job card)",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_gte(profile, "age", 10,
                      "Must be 10 or older (minors 10+ with guardian)",
                      "Any Indian citizen aged 10+ (minors 10+ with guardian)", result)

        self.eval_eq(profile, "indian_citizen", True,
                     "Must be Indian citizen",
                     "Indian citizens only", result)

        result.gap_analysis = "PMJDY is the foundation for all DBT schemes. Open this first if you don't have a bank account."
