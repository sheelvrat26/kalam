from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class APY(BaseScheme):
    scheme_id = "apy"
    scheme_name = "Atal Pension Yojana"
    documents_required = [
        "Aadhaar card",
        "Mobile number",
        "Active savings bank account",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_between(profile, "age", 18, 40,
                          "Age must be 18-40",
                          "Age 18-40 years", result)

        self.eval_eq(profile, "bank_account_active", True,
                     "Must have active bank account",
                     "Must have active savings bank account", result, hard=False)

        self.eval_eq(profile, "income_tax_payer", False,
                     "Must not be income tax payer",
                     "Income tax payers barred from Oct 2022", result, hard=False)

        self.eval_eq(profile, "statutory_social_security_member", False,
                     "Must not be member of statutory social security scheme",
                     "Not a member of any statutory social security scheme (EPF/EPS/NPS)", result, hard=False)

        # Ambiguity: former tax payer
        if profile.income_tax_payer is False:
            self.add_ambiguity(result, "income_tax_payer", "income_self_declared",
                               "Rule says 'is or has been an income-tax payer' — implies permanent disqualification once ITR filed. Strict interpretation applied.")
