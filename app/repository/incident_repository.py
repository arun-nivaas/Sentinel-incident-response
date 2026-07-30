from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.interface.incident_interface import IIncidentInterface
from app.models.raw_incident import RawIncident


class IncidentRepository(IIncidentInterface):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def find_by_payload(self, raw_payload: str) -> RawIncident | None:

        result = await self.db.execute(
            select(RawIncident).where(RawIncident.raw_payload == raw_payload)
        )
        return result.scalar_one_or_none()

    async def create(self, raw_payload: str, source: str) -> RawIncident:

        new_incident = RawIncident(raw_payload=raw_payload, source=source)
        self.db.add(new_incident)
        await self.db.commit()
        await self.db.refresh(new_incident)
        return new_incident
