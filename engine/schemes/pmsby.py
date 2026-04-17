from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class PMSBY(BaseScheme):
    scheme_id = "pmsby"
    scheme_name = "PM Suraksha Bima Yojana"
    documents_required = [
        "Bank account with auto-debit consent",
        "Aadhaar card",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_between(profile, "age", 18, 70,
                          "Age must be 18-70",
                          "Age 18-70 years", result)

        self.eval_eq(profile, "bank_account_active", True,
                     "Must have active bank account",
                     "Must have active savings bank account", result, hard=False)

        # Note overlap with PMJDY
        if profile.has_bank_account:
            result.gap_analysis = "Note: If you have a PMJDY account with RuPay card, you already have ₹2L free accidental cover. PMSBY provides the same for ₹20/year."
