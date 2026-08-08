from typing import Any, Dict

from langsmith.schemas import Example, Run

# from evaluation.scorers.groundedness_scorer import check_stack_trace_groundedness


def field_accuracy_evaluator(run: Run, example: Example) -> Dict[str, Any]:

    expected = example.outputs or {}  # ← guard against None here too
    actual = run.outputs or {}

    if not expected:
        return {
            "key": "field_accuracy",
            "score": None,
            "comment": "No reference outputs available",
        }

    correct = 0
    total = 0
    for field_name, expected_value in expected.items():
        total += 1
        actual_value = actual.get(field_name)
        if isinstance(expected_value, str):
            match = (expected_value or "").strip().lower() == (
                actual_value or ""
            ).strip().lower()
        else:
            match = expected_value == actual_value
        if match:
            correct += 1

    score = correct / total if total else 0.0
    return {"key": "field_accuracy", "score": score}


def schema_validity_evaluator(run: Run, example: Example) -> Dict[str, Any]:

    is_valid = run.error is None
    return {"key": "schema_validity", "score": 1.0 if is_valid else 0.0}
