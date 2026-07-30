from abc import ABC, abstractmethod

from app.models.agent_finding import AgentFinding
from app.models.github_action import GithubActionFinding
from app.models.parsed_incident import ParsedIncident
from app.models.raw_incident import RawIncident


class IIncidentProcessInterface(ABC):
    @abstractmethod
    async def rollback(self) -> None:
        pass

    @abstractmethod
    async def get_raw_by_id(self, incident_id: int) -> RawIncident | None:
        pass

    @abstractmethod
    async def get_parsed_by_raw_id(self, raw_incident_id: int) -> ParsedIncident | None:
        pass

    @abstractmethod
    async def save_processed_incident(
        self,
        raw: RawIncident,
        parsed: ParsedIncident,
        findings: list[AgentFinding],
        github_finding: GithubActionFinding,
    ) -> ParsedIncident:
        pass
