from engine.schemes.base import BaseScheme
from engine.models import Profile, MatchResult


class SamagraShiksha(BaseScheme):
    scheme_id = "samagra_shiksha"
    scheme_name = "Samagra Shiksha Abhiyan"
    documents_required = [
        "School enrollment (automatic)",
        "Aadhaar (for DBT components)",
    ]

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        self.eval_eq(profile, "enrolled_in_govt_or_aided_school", True,
                     "Must be enrolled in govt/aided school",
                     "Students in government or government-aided schools, pre-primary to Class 12", result)

        # Additional benefits — soft rules
        if profile.child_with_special_needs:
            result.gap_analysis = "CWSN: Eligible for ₹3,500/year + inclusive education support."

        if profile.out_of_school_child and profile.age is not None and profile.age <= 14:
            result.gap_analysis = "Out-of-school child under 14: Eligible for bridge courses."

        self.add_ambiguity(result, "enrolled_in_govt_or_aided_school", "scheme_version_unclear",
                           "This is institutional/supply-side. Benefits flow through school enrollment, not individual application. 'Aided school' definition varies.")
