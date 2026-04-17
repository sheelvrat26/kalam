from dataclasses import dataclass, field
from enum import Enum


class RuleResult(Enum):
    PASS = "pass"
    FAIL = "fail"
    UNKNOWN = "unknown"


class EligibilityStatus(Enum):
    ELIGIBLE = "eligible"
    INELIGIBLE = "ineligible"
    LIKELY_ELIGIBLE = "likely_eligible"
    INSUFFICIENT_DATA = "insufficient_data"


@dataclass
class RuleEvaluation:
    rule_name: str
    field: str
    result: RuleResult
    expected: str
    actual: str
    source_text: str
    is_hard_disqualifier: bool = False
    ambiguity_note: str = ""


@dataclass
class MatchResult:
    scheme_id: str
    scheme_name: str
    status: EligibilityStatus
    confidence: int  # 0-100
    rule_evaluations: list = field(default_factory=list)
    missing_fields: list = field(default_factory=list)
    ambiguous_fields: list = field(default_factory=list)
    explanation: str = ""
    documents_needed: list = field(default_factory=list)
    gap_analysis: str = ""
    disqualification_reason: str = ""

    def add_rule(self, rule_eval: RuleEvaluation):
        self.rule_evaluations.append(rule_eval)

    @property
    def passed_rules(self):
        return [r for r in self.rule_evaluations if r.result == RuleResult.PASS]

    @property
    def failed_rules(self):
        return [r for r in self.rule_evaluations if r.result == RuleResult.FAIL]

    @property
    def unknown_rules(self):
        return [r for r in self.rule_evaluations if r.result == RuleResult.UNKNOWN]


@dataclass
class Profile:
    # Personal
    age: int = None
    gender: str = None  # "male", "female", "other"
    marital_status: str = None  # "single", "married", "widow", "divorced"
    indian_citizen: bool = True

    # Location
    state: str = None
    urban_rural: str = None  # "urban", "rural", "peri-urban"

    # Economic
    occupation: str = None
    annual_income: int = None
    income_tax_payer: bool = None
    bpl_status: bool = None
    ration_card_type: str = None  # "AAY", "PHH", "APL", None

    # SECC
    secc_2011_eligible: bool = None
    secc_deprivation_category: str = None  # D1-D7 or urban occupation

    # Land & property
    land_ownership_acres: float = None
    owns_house_anywhere: bool = None
    previously_received_housing_subsidy: bool = None

    # Employment & social security
    regular_govt_employee: bool = None
    constitutional_office_holder: bool = None
    monthly_pension_gte_10000: bool = None
    professional_license: bool = None  # doctor/lawyer/CA/engineer/architect
    institutional_landholder: bool = None
    in_formal_employment: bool = None
    statutory_social_security_member: bool = None  # EPF/EPS/NPS

    # Banking & documents
    has_bank_account: bool = None
    bank_account_active: bool = None
    has_aadhaar: bool = None
    aadhaar_linked_to_bank: bool = None

    # Family
    pregnant_or_lactating: bool = None
    govt_employee_with_maternity_leave: bool = None
    child_gender: str = None  # for SSY
    child_age: int = None  # for SSY
    family_ssy_accounts: int = None
    family_member_already_enrolled_vishwakarma: bool = None
    opener_relationship: str = None  # for SSY: "parent", "legal_guardian"

    # NSAP specific
    disability_percentage: int = None
    primary_breadwinner_death: bool = None
    deceased_age: int = None

    # Vendor specific
    has_vending_credential: bool = None
    existing_lpg_in_household: bool = None

    # Education specific
    enrolled_in_govt_or_aided_school: bool = None
    child_with_special_needs: bool = None
    out_of_school_child: bool = None

    # Category
    caste_category: str = None  # "general", "obc", "obc_creamy", "sc", "st"
    has_eshram_card: bool = None
    has_mgnrega_job_card: bool = None
    enrolled_in_pmjay: bool = None
    enrolled_in_pm_kisan: bool = None
    has_nfsa_ration_card: bool = None
    willing_to_do_unskilled_manual_work: bool = None

    def get(self, field_name):
        return getattr(self, field_name, None)
