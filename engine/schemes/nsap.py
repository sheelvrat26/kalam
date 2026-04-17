from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class IGNOAPS(BaseScheme):
    scheme_id = "nsap_ignoaps"
    scheme_name = "NSAP - Old Age Pension (IGNOAPS)"
    documents_required = [
        "Aadhaar card",
        "BPL certificate/ration card",
        "Age proof",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_gte(profile, "age", 60,
                      "Must be 60 or older",
                      "Senior citizens aged 60 years and above", result)

        self.eval_eq(profile, "bpl_status", True,
                     "Must be BPL or destitute",
                     "Must belong to BPL household or be destitute", result)

        # Benefit tier info
        if profile.age is not None:
            if profile.age >= 80:
                result.gap_analysis = "Age 80+ tier: ₹500/month (central) + state top-up"
            elif profile.age >= 60:
                result.gap_analysis = "Age 60-79 tier: ₹200/month (central) + state top-up"

        # BPL ambiguity
        self.add_ambiguity(result, "bpl_status", "bpl_unverified",
                           "BPL definition varies by state. 'Destitute' not quantitatively defined. Central amount ₹200-500 — actual benefit depends on state top-up (₹0 to ₹1,800).")


class IGNWPS(BaseScheme):
    scheme_id = "nsap_ignwps"
    scheme_name = "NSAP - Widow Pension (IGNWPS)"
    documents_required = [
        "Aadhaar card",
        "BPL certificate/ration card",
        "Death certificate of spouse",
        "Age proof",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_eq(profile, "marital_status", "widow",
                     "Must be a widow",
                     "Widows aged 40-59", result)

        self.eval_between(profile, "age", 40, 59,
                          "Age must be 40-59",
                          "Age 40-59 years", result)

        self.eval_eq(profile, "bpl_status", True,
                     "Must be BPL",
                     "Must belong to BPL household", result)

        self.add_ambiguity(result, "bpl_status", "bpl_unverified",
                           "BPL definition varies by state.")

        # Transition note
        if profile.age is not None and profile.age >= 58:
            result.gap_analysis = "Approaching age 60 — will transition from IGNWPS to IGNOAPS. Administrative handoff process varies by state."


class IGNDPS(BaseScheme):
    scheme_id = "nsap_igndps"
    scheme_name = "NSAP - Disability Pension (IGNDPS)"
    documents_required = [
        "Aadhaar card",
        "BPL certificate/ration card",
        "Disability certificate (from certified medical authority)",
        "Age proof",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_between(profile, "age", 18, 59,
                          "Age must be 18-59",
                          "Age 18-59 years", result)

        self.eval_gte(profile, "disability_percentage", 80,
                      "Disability must be 80% or more",
                      "80% or more disability (central guideline)", result)

        self.eval_eq(profile, "bpl_status", True,
                     "Must be BPL",
                     "Must belong to BPL household", result)

        # Critical ambiguity: 80% vs 40%
        if profile.disability_percentage is not None and 40 <= profile.disability_percentage < 80:
            self.add_ambiguity(result, "disability_percentage", "disability_threshold",
                               "Central guideline says 80%, but many states implement at 40% (RPwD Act benchmark). Your state may accept 40-79%. Verify locally.")

        self.add_ambiguity(result, "bpl_status", "bpl_unverified",
                           "BPL definition varies by state.")


class NFBS(BaseScheme):
    scheme_id = "nsap_nfbs"
    scheme_name = "NSAP - National Family Benefit Scheme"
    documents_required = [
        "Aadhaar card (of applicant)",
        "Death certificate of primary breadwinner",
        "BPL certificate/ration card",
        "Relationship proof to deceased",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_eq(profile, "primary_breadwinner_death", True,
                     "Primary breadwinner must have died",
                     "Death of primary breadwinner of BPL household", result)

        self.eval_between(profile, "deceased_age", 18, 59,
                          "Deceased must have been 18-59",
                          "Deceased was aged 18-59", result)

        self.eval_eq(profile, "bpl_status", True,
                     "Must be BPL",
                     "Must belong to BPL household", result)

        self.add_ambiguity(result, "bpl_status", "bpl_unverified",
                           "BPL definition varies by state.")
