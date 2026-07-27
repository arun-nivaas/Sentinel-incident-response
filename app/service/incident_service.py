from app.repository.incident_repository import IncidentRepository
from app.schemas import IncidentCreate
from app.models.raw_incident import RawIncident
from sqlalchemy.exc import SQLAlchemyError
from app.core.exception import DatabaseException

class IncidentService:
    def __init__(self,repository:IncidentRepository):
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