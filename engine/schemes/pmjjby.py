from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class PMJJBY(BaseScheme):
    scheme_id = "pmjjby"
    scheme_name = "PM Jeevan Jyoti Bima Yojana"
    documents_required = [
        "Bank account with auto-debit",
        "Aadhaar (must be linked to bank)",
        "Nomination form",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_between(profile, "age", 18, 50,
                          "Age must be 18-50",
                          "Age 18-50 years. Renewable until 55 for those enrolled before 50.", result)

        self.eval_eq(profile, "bank_account_active", True,
                     "Must have active bank account",
                     "Must have active savings bank account", result, hard=False)

        self.eval_eq(profile, "aadhaar_linked_to_bank", True,
                     "Aadhaar must be linked to bank account",
                     "Aadhaar must be linked to bank account", result, hard=False)
