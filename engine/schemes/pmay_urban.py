from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class PMAYUrban(BaseScheme):
    scheme_id = "pmay_urban"
    scheme_name = "PMAY (Urban)"
    documents_required = [
        "Aadhaar (all adult family members)",
        "Income proof/affidavit",
        "Bank account",
        "Self-declaration of no existing pucca house",
    ]

    INCOME_CATEGORIES = {
        "EWS": (0, 300000, "6.5%"),
        "LIG": (300001, 600000, "6.5%"),
        "MIG_I": (600001, 1200000, "4%"),
        "MIG_II": (1200001, 1800000, "3%"),
    }

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_eq(profile, "urban_rural", "urban",
                     "Must reside in urban area",
                     "Urban housing scheme", result)

        self.eval_eq(profile, "owns_house_anywhere", False,
                     "Must not own pucca house anywhere in India",
                     "Should not own a pucca house anywhere in India (any family member)", result)

        self.eval_eq(profile, "previously_received_housing_subsidy", False,
                     "Must not have received prior housing subsidy",
                     "Should not have availed central housing subsidy before", result)

        self.eval_lte(profile, "annual_income", 1800000,
                      "Annual income must be ≤ ₹18 lakh",
                      "Income categories: EWS ≤3L, LIG 3-6L, MIG-I 6-12L, MIG-II 12-18L", result)

        # Determine income category for gap analysis
        if profile.annual_income is not None:
            for cat, (low, high, rate) in self.INCOME_CATEGORIES.items():
                if low <= profile.annual_income <= high:
                    result.gap_analysis = f"Income category: {cat} — subsidy rate {rate}"
                    break

        # Ambiguities
        if profile.annual_income is not None:
            self.add_ambiguity(result, "annual_income", "income_self_declared",
                               "Income is self-declared for PMAY-U. No standard verification mechanism across states.")

        self.add_ambiguity(result, "family_definition", "family_definition",
                           "PMAY-U family = husband, wife, unmarried children. Adult married children = separate family.")

        if profile.urban_rural == "peri-urban":
            self.add_ambiguity(result, "urban_rural", "urban_rural_boundary",
                               "Peri-urban areas may fall outside PMAY-U while also being excluded from PMAY-G.")
