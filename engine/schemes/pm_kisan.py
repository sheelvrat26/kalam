from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class PMKisan(BaseScheme):
    scheme_id = "pm_kisan"
    scheme_name = "PM Kisan Samman Nidhi"
    documents_required = [
        "Aadhaar card (mandatory for eKYC)",
        "Land records (Khasra-Khatauni)",
        "Bank account details (for DBT)",
        "Mobile number (for OTP-based eKYC)",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_eq(profile, "occupation", "farmer",
                     "Occupation must be farmer",
                     "All land-holding farmer families eligible", result)

        self.eval_gt(profile, "land_ownership_acres", 0,
                     "Must own agricultural land",
                     "Landholding farmer families — tenant farmers excluded", result)

        self.eval_eq(profile, "income_tax_payer", False,
                     "Must not be income tax payer",
                     "Should not have paid income tax in the last assessment year", result, hard=False)

        self.eval_exclusion(profile, "constitutional_office_holder",
                     "Must not hold constitutional office",
                     "Former and present holders of constitutional posts excluded", result)

        self.eval_exclusion(profile, "monthly_pension_gte_10000",
                     "Monthly pension must be < ₹10,000",
                     "Retired pensioners with monthly pension of ₹10,000+ excluded", result)

        self.eval_exclusion(profile, "professional_license",
                     "Must not hold professional license",
                     "Professionals like doctors, engineers, lawyers, CAs excluded", result)

        self.eval_exclusion(profile, "institutional_landholder",
                     "Must not be institutional landholder",
                     "Institutional landholders not eligible", result)

        self.eval_exclusion(profile, "regular_govt_employee",
                     "Must not be regular govt employee",
                     "Serving or retired officers/employees of central/state govt excluded", result)

        # Ambiguity: land ceiling
        if profile.land_ownership_acres is not None and profile.land_ownership_acres > 5:
            self.add_ambiguity(result, "land_ownership_acres", "land_ceiling_contradictory",
                               "Some sources cite a 2-hectare cap on landholding. Scheme was expanded in 2019 to all farmers, but old sources still circulate. Verify with local agriculture office.")
