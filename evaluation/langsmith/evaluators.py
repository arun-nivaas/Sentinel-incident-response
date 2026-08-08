from typing import Any, Dict

from langsmith.schemas import Example, Run

# from evaluation.scorers.groundedness_scorer import check_stack_trace_groundedness


def field_accuracy_evaluator(run: Run, example: Example) -> Dict[str, Any]:
    """
    Compares the agent's actual output (run.outputs) against the
    golden expected output (example.outputs), field by field.
    """
    expected = example.outputs
    actual: Any = run.outputs or {}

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


# def stack_trace_groundedness_evaluator(run: Run, example: Example) -> Dict[str, Any]:

#     raw_log = example.inputs.get("raw_payload", "")
#     actual: Any = run.outputs or {}
#     extracted_stack_trace = actual.get("stack_trace")

#     result = check_stack_trace_groundedness(
#         extracted_stack_trace=extracted_stack_trace,
#         raw_log=raw_log,
#     )

#     return {
#         "key": "stack_trace_groundedness",
#         "score": 1.0 if result.is_grounded else 0.0,
#         "comment": result.reason,
#     }
