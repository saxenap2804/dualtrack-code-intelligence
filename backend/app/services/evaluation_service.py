from typing import List
from app.models.generation_models import SpecItem
from app.models.validation_models import ValidationItem


def compute_metrics(specs: List[SpecItem], validations: List[ValidationItem]):
    total = len(specs)

    if total == 0:
        return {}

    # Agreement = avg validation score
    avg_agreement = sum(v.score for v in validations) / total

    # Pass rate
    pass_count = sum(1 for v in validations if v.status == "pass")
    pass_rate = pass_count / total

    # Warning + fail
    warning_count = sum(1 for v in validations if v.status == "warning")
    fail_count = sum(1 for v in validations if v.status == "fail")

    return {
        "total_items": total,
        "avg_agreement": round(avg_agreement, 3),
        "pass_rate": round(pass_rate, 3),
        "warnings": warning_count,
        "fails": fail_count,
    }