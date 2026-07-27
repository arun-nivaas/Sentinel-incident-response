from typing import Any,Dict
import inspect
from app.agentic_workflow.nodes.base_node import BaseNode
from app.agentic_workflow.state.incident_state import IncidentState
from langchain_core.runnables import RunnableConfig

class NodeExecutionError(Exception):
    pass

class AgentNode(BaseNode):
    def __init__(self, agent:Any, method_name: str):
        self.agent = agent
        self.method_name = method_name
        self.method = getattr(agent, method_name)
        signature = inspect.signature(self.method)
        self.required_keys = [
            name for name, param in signature.parameters.items()
            if param.default is inspect.Parameter.empty  
        ]

    async def __call__(self, state: IncidentState,config: RunnableConfig) -> Dict[str, Any]:
        missing = [key for key in self.required_keys if key not in state]
        if missing:
            raise NodeExecutionError(f"{self.method_name} is missing required state keys: {missing}")

        kwargs:Dict[str,Any] = {key: state[key] for key in self.required_keys}

        try:
            result = await self.method(**kwargs)
        except Exception as e:
            raise NodeExecutionError(f"{self.method_name} failed: {e}") from e

        return result.model_dump()