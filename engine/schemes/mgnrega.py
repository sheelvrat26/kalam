from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class MGNREGA(BaseScheme):
    scheme_id = "mgnrega"
    scheme_name = "MGNREGA"
    documents_required = [
        "Aadhaar card (for DBT wage payment)",
        "Photograph",
        "Application to Gram Panchayat",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_eq(profile, "urban_rural", "rural",
                     "Must reside in rural area",
                     "All adult members of rural households eligible", result)

        self.eval_gte(profile, "age", 18,
                      "Must be 18 or older",
                      "Adult members (18+) of rural households", result)

        self.eval_eq(profile, "willing_to_do_unskilled_manual_work", True,
                     "Must be willing to do unskilled manual work",
                     "Willing to do unskilled manual work", result, hard=False)

        # Peri-urban ambiguity
        if profile.urban_rural == "peri-urban":
            self.add_ambiguity(result, "urban_rural", "urban_rural_boundary",
                               "Peri-urban classification is state-specific. Check if your area falls under gram panchayat (rural) or nagar palika (urban).")
