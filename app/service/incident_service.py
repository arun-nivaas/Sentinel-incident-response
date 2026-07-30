from sqlalchemy.exc import SQLAlchemyError

from app.core.exception import DatabaseException
from app.interface.incident_interface import IIncidentInterface
from app.models.raw_incident import RawIncident
from app.schemas import IncidentCreate


class IncidentService:
    def __init__(self, repository: IIncidentInterface):
        self.repository = repository

    async def create_or_get_existing(self, incident: IncidentCreate) -> RawIncident:
        try:
            existing = await self.repository.find_by_payload(incident.raw_payload)
            if existing:
                return existing

            return await self.repository.create(
                raw_payload=incident.raw_payload,
                source=incident.source,
            )

        except SQLAlchemyError as e:
            raise DatabaseException(
                message="Failed to create incident",
                details=str(e),
            ) from e
