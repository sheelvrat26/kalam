from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class PMSVANidhi(BaseScheme):
    scheme_id = "pm_svanidhi"
    scheme_name = "PM SVANidhi"
    documents_required = [
        "Aadhaar card",
        "Mobile number",
        "Bank account",
        "Vending certificate/ULB letter",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_eq(profile, "occupation", "street_vendor",
                     "Must be a street vendor",
                     "Must be a street vendor", result)

        self.eval_eq(profile, "urban_rural", "urban",
                     "Must be in urban area",
                     "Urban street vendors only", result)

        self.eval_eq(profile, "has_vending_credential", True,
                     "Must have vending certificate/ULB verification",
                     "Must have vending certificate, ULB recommendation, surveyed in vendor survey, or self-certified with ULB verification", result, hard=False)

        # Ambiguity
        if profile.has_vending_credential is True:
            self.add_ambiguity(result, "has_vending_credential", "occupation_subjective",
                               "Many vendors not in ULB surveys (especially post-COVID migrants). Self-certification acceptance varies by city.")
