from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult

EIGHTEEN_TRADES = [
    "carpenter", "boat_maker", "armourer", "blacksmith",
    "hammer_tool_kit_maker", "locksmith", "goldsmith", "potter",
    "sculptor", "cobbler", "mason", "basket_mat_broom_maker",
    "doll_toy_maker", "barber", "garland_maker", "washerman",
    "tailor", "fishing_net_maker",
]


class PMVishwakarma(BaseScheme):
    scheme_id = "pm_vishwakarma"
    scheme_name = "PM Vishwakarma"
    documents_required = [
        "Aadhaar card",
        "Mobile number",
        "Bank account",
        "Ration card/family ID",
        "Gram Panchayat verification",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_in(profile, "occupation", EIGHTEEN_TRADES,
                     "Must practice one of 18 traditional trades",
                     "Must practice one of 18 traditional trades", result)

        self.eval_gte(profile, "age", 18,
                      "Must be 18 or older",
                      "Minimum 18 years of age", result)

        self.eval_exclusion(profile, "in_formal_employment",
                     "Must not be in formal employment",
                     "Not in formal/regular employment", result)

        self.eval_exclusion(profile, "family_member_already_enrolled_vishwakarma",
                     "No other family member already enrolled",
                     "Only one member per family can enroll", result)

        # Ambiguities
        self.add_ambiguity(result, "occupation", "occupation_subjective",
                           "Officially occupation-based, not caste-based. But GP-level verification may apply caste screening in practice.")

        if profile.in_formal_employment is False:
            self.add_ambiguity(result, "in_formal_employment", "occupation_subjective",
                               "'Not in formal employment' — wage threshold or contractual status not defined.")
