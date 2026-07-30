from abc import ABC,abstractmethod
from app.models.raw_incident import RawIncident

class IIncidentInterface(ABC):

    @abstractmethod
    async def find_by_payload(self, raw_payload:str)-> RawIncident | None:
        pass
         
    @abstractmethod   
    async def create(self,raw_payload:str,source:str) -> RawIncident:
        pass