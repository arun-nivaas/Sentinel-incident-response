from typing import Literal, Optional, TypedDict


class IncidentState(TypedDict):
    raw_incident_id: int
    raw_payload: str
    service_name: Optional[str]
    error_type: Optional[str]
    stack_trace: Optional[str]
    endpoint: Optional[str]
    occurrence_count: Optional[int]
    occurred_at: Optional[str]
    root_cause_hypothesis: Optional[str]
    root_cause_confidence: Optional[float]
    rag_grounded: Optional[bool]
    root_cause_retry_count: Optional[int]
    recurrence_count: Optional[int]
    severity_level: Optional[Literal["P1", "P2", "P3", "P4"]]
    severity_reasoning: Optional[str]
    severity_confidence: Optional[float]
    suggested_fix: Optional[str]
    fix_confidence: Optional[float]
    github_issue_body: Optional[str]
    github_issue_url: Optional[str]
    github_issue_number: Optional[int]
