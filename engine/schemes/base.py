from engine.models import Profile, MatchResult, RuleEvaluation, RuleResult


class BaseScheme:
    scheme_id = ""
    scheme_name = ""
    documents_required = []

    def check_eligibility(self, profile: Profile) -> MatchResult:
        result = MatchResult(
            scheme_id=self.scheme_id,
            scheme_name=self.scheme_name,
            status=None,
            confidence=0,
            documents_needed=self.documents_required,
        )
        self.evaluate_rules(profile, result)
        return result

    def evaluate_rules(self, profile: Profile, result: MatchResult):
        raise NotImplementedError

    def eval_eq(self, profile, field, expected, rule_name, source_text, result, hard=True):
        actual = profile.get(field)
        if actual is None:
            result.missing_fields.append(field)
            result.add_rule(RuleEvaluation(
                rule_name=rule_name, field=field, result=RuleResult.UNKNOWN,
                expected=str(expected), actual="not provided",
                source_text=source_text, is_hard_disqualifier=hard,
            ))
            return RuleResult.UNKNOWN

        passed = actual == expected
        r = RuleResult.PASS if passed else RuleResult.FAIL
        result.add_rule(RuleEvaluation(
            rule_name=rule_name, field=field, result=r,
            expected=str(expected), actual=str(actual),
            source_text=source_text, is_hard_disqualifier=hard,
        ))
        return r

    def eval_gte(self, profile, field, threshold, rule_name, source_text, result, hard=True):
        actual = profile.get(field)
        if actual is None:
            result.missing_fields.append(field)
            result.add_rule(RuleEvaluation(
                rule_name=rule_name, field=field, result=RuleResult.UNKNOWN,
                expected=f">= {threshold}", actual="not provided",
                source_text=source_text, is_hard_disqualifier=hard,
            ))
            return RuleResult.UNKNOWN

        passed = actual >= threshold
        r = RuleResult.PASS if passed else RuleResult.FAIL
        result.add_rule(RuleEvaluation(
            rule_name=rule_name, field=field, result=r,
            expected=f">= {threshold}", actual=str(actual),
            source_text=source_text, is_hard_disqualifier=hard,
        ))
        return r

    def eval_lte(self, profile, field, threshold, rule_name, source_text, result, hard=True):
        actual = profile.get(field)
        if actual is None:
            result.missing_fields.append(field)
            result.add_rule(RuleEvaluation(
                rule_name=rule_name, field=field, result=RuleResult.UNKNOWN,
                expected=f"<= {threshold}", actual="not provided",
                source_text=source_text, is_hard_disqualifier=hard,
            ))
            return RuleResult.UNKNOWN

        passed = actual <= threshold
        r = RuleResult.PASS if passed else RuleResult.FAIL
        result.add_rule(RuleEvaluation(
            rule_name=rule_name, field=field, result=r,
            expected=f"<= {threshold}", actual=str(actual),
            source_text=source_text, is_hard_disqualifier=hard,
        ))
        return r

    def eval_between(self, profile, field, low, high, rule_name, source_text, result, hard=True):
        actual = profile.get(field)
        if actual is None:
            result.missing_fields.append(field)
            result.add_rule(RuleEvaluation(
                rule_name=rule_name, field=field, result=RuleResult.UNKNOWN,
                expected=f"{low}-{high}", actual="not provided",
                source_text=source_text, is_hard_disqualifier=hard,
            ))
            return RuleResult.UNKNOWN

        passed = low <= actual <= high
        r = RuleResult.PASS if passed else RuleResult.FAIL
        result.add_rule(RuleEvaluation(
            rule_name=rule_name, field=field, result=r,
            expected=f"{low}-{high}", actual=str(actual),
            source_text=source_text, is_hard_disqualifier=hard,
        ))
        return r

    def eval_in(self, profile, field, valid_values, rule_name, source_text, result, hard=True):
        actual = profile.get(field)
        if actual is None:
            result.missing_fields.append(field)
            result.add_rule(RuleEvaluation(
                rule_name=rule_name, field=field, result=RuleResult.UNKNOWN,
                expected=f"one of {valid_values}", actual="not provided",
                source_text=source_text, is_hard_disqualifier=hard,
            ))
            return RuleResult.UNKNOWN

        passed = actual in valid_values
        r = RuleResult.PASS if passed else RuleResult.FAIL
        result.add_rule(RuleEvaluation(
            rule_name=rule_name, field=field, result=r,
            expected=f"one of {valid_values}", actual=str(actual),
            source_text=source_text, is_hard_disqualifier=hard,
        ))
        return r

    def eval_gt(self, profile, field, threshold, rule_name, source_text, result, hard=True):
        actual = profile.get(field)
        if actual is None:
            result.missing_fields.append(field)
            result.add_rule(RuleEvaluation(
                rule_name=rule_name, field=field, result=RuleResult.UNKNOWN,
                expected=f"> {threshold}", actual="not provided",
                source_text=source_text, is_hard_disqualifier=hard,
            ))
            return RuleResult.UNKNOWN

        passed = actual > threshold
        r = RuleResult.PASS if passed else RuleResult.FAIL
        result.add_rule(RuleEvaluation(
            rule_name=rule_name, field=field, result=r,
            expected=f"> {threshold}", actual=str(actual),
            source_text=source_text, is_hard_disqualifier=hard,
        ))
        return r

    def eval_exclusion(self, profile, field, rule_name, source_text, result):
        """For 'must NOT be True' rules on rare conditions (constitutional office, professional license, etc.).
        UNKNOWN → presumed not (PASS). True → hard FAIL. False → confirmed PASS."""
        actual = profile.get(field)
        if actual is None:
            result.add_rule(RuleEvaluation(
                rule_name=rule_name, field=field, result=RuleResult.PASS,
                expected="False (not applicable)", actual="unknown (presumed not)",
                source_text=source_text, is_hard_disqualifier=False,
            ))
            return RuleResult.PASS
        if actual is True:
            result.add_rule(RuleEvaluation(
                rule_name=rule_name, field=field, result=RuleResult.FAIL,
                expected="False", actual="True",
                source_text=source_text, is_hard_disqualifier=True,
            ))
            return RuleResult.FAIL
        result.add_rule(RuleEvaluation(
            rule_name=rule_name, field=field, result=RuleResult.PASS,
            expected="False", actual="False",
            source_text=source_text, is_hard_disqualifier=False,
        ))
        return RuleResult.PASS

    def add_ambiguity(self, result, field, penalty_key, note):
        result.ambiguous_fields.append({
            "field": field,
            "penalty_key": penalty_key,
            "note": note,
        })
