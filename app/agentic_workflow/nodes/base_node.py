from abc import ABC,abstractmethod
from app.agentic_workflow.state.incident_state import IncidentState
from typing import Dict,Any
from langchain_core.runnables import RunnableConfig

class BaseNode(ABC):

    @abstractmethod
    async def __call__(self, state: IncidentState, config: RunnableConfig) -> Dict[str,Any]:
        raise NotImplementedError