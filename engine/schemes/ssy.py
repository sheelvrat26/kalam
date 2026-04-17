from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class SSY(BaseScheme):
    scheme_id = "ssy"
    scheme_name = "Sukanya Samriddhi Yojana"
    documents_required = [
        "Birth certificate of girl child",
        "Identity/address proof of parent/guardian",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_eq(profile, "child_gender", "female",
                     "Account is for girl child only",
                     "Account for girl child only", result)

        self.eval_lte(profile, "child_age", 10,
                      "Girl must be under 10 years old",
                      "Girl child must be under 10 years of age", result)

        self.eval_in(profile, "opener_relationship", ["parent", "legal_guardian"],
                     "Must be opened by parent or legal guardian",
                     "Account opened by parent or legal guardian", result, hard=False)

        self.eval_lte(profile, "family_ssy_accounts", 2,
                      "Maximum 2 SSY accounts per family",
                      "Maximum 2 accounts per family. Exception: twins/triplets allow 3.", result, hard=False)
