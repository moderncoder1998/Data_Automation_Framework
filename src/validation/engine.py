from dataclasses import dataclass
from typing import Callable


@dataclass
class ValidationRule:
    test_case_id: str
    test_case_name: str
    business_rule: str
    check: Callable


class ValidationEngine:
    def __init__(self, rules):
        self.rules = rules

    def run(self, dataframe):
        results = []
        for rule in self.rules:
            status, actual_result, failed_records = rule.check(dataframe)
            results.append({
                "test_case_id": rule.test_case_id,
                "test_case_name": rule.test_case_name,
                "business_rule": rule.business_rule,
                "actual_result": actual_result,
                "failed_records": failed_records,
                "status": status,
            })
        return results
