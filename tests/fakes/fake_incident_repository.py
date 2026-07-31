from app.interface.incident_interface import IIncidentInterface
from app.models.raw_incident import RawIncident


class FakeIncidentRepository(IIncidentInterface):
    def __init__(self):
        self.storage: dict[str, RawIncident] = {}
        self.create_call_count = 0
        self.find_call_count = 0
        self.raise_on_find: Exception | None = None
        self.raise_on_create: Exception | None = None

    async def find_by_payload(self, raw_payload: str) -> RawIncident | None:
        self.find_call_count += 1
        if self.raise_on_find:
            raise self.raise_on_find
        return self.storage.get(raw_payload)

    async def create(self, raw_payload: str, source: str) -> RawIncident:
        self.create_call_count += 1
        if self.raise_on_create:
            raise self.raise_on_create
        incident = RawIncident(id=1, raw_payload=raw_payload, source=source)
        self.storage[raw_payload] = incident
        return incident
