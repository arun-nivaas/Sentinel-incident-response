from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.interface.incident_process_interface import IIncidentProcessInterface
from app.models.agent_finding import AgentFinding
from app.models.github_action import GithubActionFinding
from app.models.parsed_incident import ParsedIncident
from app.models.raw_incident import RawIncident


class IncidentProcessRepository(IIncidentProcessInterface):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def rollback(self) -> None:
        await self.db.rollback()

    async def get_raw_by_id(self, incident_id: int) -> RawIncident | None:
        result = await self.db.execute(
            select(RawIncident).where(RawIncident.id == incident_id)
        )
        return result.scalar_one_or_none()

    async def get_parsed_by_raw_id(self, raw_incident_id: int) -> ParsedIncident | None:
        result = await self.db.execute(
            select(ParsedIncident).where(
                ParsedIncident.raw_incident_id == raw_incident_id
            )
        )
        return result.scalar_one_or_none()

    async def save_processed_incident(
        self,
        raw: RawIncident,
        parsed: ParsedIncident,
        findings: list[AgentFinding],
        github_finding: GithubActionFinding,
    ) -> ParsedIncident:
        self.db.add(parsed)
        for f in findings:
            self.db.add(f)
        self.db.add(github_finding)
        raw.status = "processed"
        await self.db.commit()
        await self.db.refresh(parsed)
        return parsed
