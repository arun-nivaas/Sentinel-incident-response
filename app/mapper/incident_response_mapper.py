from typing import Any, Dict

from app.models.parsed_incident import ParsedIncident
from app.schemas import ProcessedIncidentResponse


class IncidentResponseMapper:
    """Only job: turn (ParsedIncident, final_state) into the API response shape."""

    @staticmethod
    def to_response(
        parsed: ParsedIncident, final_state: Dict[str, Any]
    ) -> ProcessedIncidentResponse:
        return ProcessedIncidentResponse(
            id=parsed.id,
            raw_incident_id=parsed.raw_incident_id,
            service_name=parsed.service_name,
            error_type=parsed.error_type,
            stack_trace=parsed.stack_trace,
            endpoint=parsed.endpoint,
            occurrence_count=parsed.occurrence_count,
            occurred_at=parsed.occurred_at,
            parsed_at=parsed.parsed_at,
            severity_hint=parsed.severity_hint,
            root_cause_hypothesis=final_state.get("root_cause_hypothesis"),
            root_cause_confidence=final_state.get("root_cause_confidence"),
            root_cause_retry_count=final_state.get("root_cause_retry_count"),
            rag_grounded=final_state.get("rag_grounded"),
            severity_level=final_state.get("severity_level"),
            severity_reasoning=final_state.get("severity_reasoning"),
            severity_confidence=final_state.get("severity_confidence"),
            suggested_fix=final_state.get("suggested_fix"),
            fix_confidence=final_state.get("fix_confidence"),
            github_issue_body=final_state.get("github_issue_body"),
            github_issue_url=final_state.get("github_issue_url"),
            github_issue_number=final_state.get("github_issue_number"),
        )
