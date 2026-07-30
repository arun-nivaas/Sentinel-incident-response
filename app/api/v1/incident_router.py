from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constant import Constants
from app.database.database import get_db
from app.interface.incident_interface import IIncidentInterface
from app.interface.incident_process_interface import IIncidentProcessInterface
from app.mapper.incident_response_mapper import IncidentResponseMapper
from app.repository.incident_process_repository import IncidentProcessRepository
from app.repository.incident_repository import IncidentRepository
from app.schemas import IncidentCreate, IncidentResponse, ProcessedIncidentResponse
from app.service.incident_process_service import IncidentProcessService
from app.service.incident_service import IncidentService

router = APIRouter(prefix=Constants.API_V1, tags=["Incident"])


def get_incident_service(db: AsyncSession = Depends(get_db)) -> IncidentService:
    """FastAPI dependency — wires repository + service together per request."""
    repository: IIncidentInterface = IncidentRepository(db)
    return IncidentService(repository)


def get_incident_process_service(
    db: AsyncSession = Depends(get_db),
) -> IncidentProcessService:
    """FastAPI dependency — wires repository + service together per request."""
    repository: IIncidentProcessInterface = IncidentProcessRepository(db)
    return IncidentProcessService(repository, db)


@router.post("/incident", response_model=IncidentResponse)
async def create_raw_incident(
    incident: IncidentCreate, service: IncidentService = Depends(get_incident_service)
):
    return await service.create_or_get_existing(incident)


@router.post(
    "/incident/{incident_id}/process", response_model=ProcessedIncidentResponse
)
async def process_raw_incident(
    incident_id: int,
    service: IncidentProcessService = Depends(get_incident_process_service),
):

    raw = await service.get_raw_incident_by_id(incident_id)
    await service.ensure_not_already_processed(incident_id)
    parsed, final_state = await service.process_incident(raw)
    return IncidentResponseMapper.to_response(parsed, final_state)
