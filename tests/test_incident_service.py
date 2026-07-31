# tests/test_incident_service.py
import pytest
from sqlalchemy.exc import SQLAlchemyError

from app.core.exception import DatabaseException
from app.models.raw_incident import RawIncident
from app.schemas import IncidentCreate
from app.service.incident_service import IncidentService
from tests.fakes.fake_incident_repository import FakeIncidentRepository


@pytest.mark.asyncio
async def test_returns_existing_incident_when_found():
    repo = FakeIncidentRepository()
    repo.storage["duplicate log"] = RawIncident(
        id=99, raw_payload="duplicate log", source="datadog"
    )
    service = IncidentService(repo)

    result = await service.create_or_get_existing(
        IncidentCreate(raw_payload="duplicate log", source="datadog")
    )

    assert result.id == 99
    assert repo.create_call_count == 0


@pytest.mark.asyncio
async def test_creates_new_incident_when_not_existing():
    repo = FakeIncidentRepository()
    service = IncidentService(repo)

    result = await service.create_or_get_existing(
        IncidentCreate(raw_payload="new log", source="sentry")
    )

    assert result.raw_payload == "new log"
    assert result.source == "sentry"
    assert repo.create_call_count == 1
    assert repo.find_call_count == 1


@pytest.mark.asyncio
async def test_raises_database_exception_when_find_fails():
    repo = FakeIncidentRepository()
    repo.raise_on_find = SQLAlchemyError("connection lost")
    service = IncidentService(repo)

    with pytest.raises(DatabaseException) as exc_info:
        await service.create_or_get_existing(
            IncidentCreate(raw_payload="x", source="y")
        )

    assert exc_info.value.message == "Failed to create incident"
    assert exc_info.value.__cause__ is not None


@pytest.mark.asyncio
async def test_raises_database_exception_when_create_fails():
    repo = FakeIncidentRepository()
    repo.raise_on_create = SQLAlchemyError("constraint violation")
    service = IncidentService(repo)

    with pytest.raises(DatabaseException):
        await service.create_or_get_existing(
            IncidentCreate(raw_payload="z", source="w")
        )


@pytest.mark.asyncio
async def test_non_sqlalchemy_errors_propagate_unwrapped():
    repo = FakeIncidentRepository()
    repo.raise_on_find = ValueError("unexpected bug")
    service = IncidentService(repo)

    with pytest.raises(ValueError):
        await service.create_or_get_existing(
            IncidentCreate(raw_payload="x", source="y")
        )
