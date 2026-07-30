from abc import ABC, abstractmethod
from typing import Any, Dict

from langchain_core.runnables import RunnableConfig

from app.agentic_workflow.state.incident_state import IncidentState


class BaseNode(ABC):
    @abstractmethod
    async def __call__(
        self, state: IncidentState, config: RunnableConfig
    ) -> Dict[str, Any]:
        raise NotImplementedError
