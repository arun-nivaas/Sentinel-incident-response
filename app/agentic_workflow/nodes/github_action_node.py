from typing import Any, Dict

from langchain_core.runnables import RunnableConfig

from app.agentic_workflow.nodes.base_node import BaseNode
from app.agentic_workflow.state.incident_state import IncidentState
from app.core.exception import NodeExecutionError
from app.core.logger import logger
from app.mcp_client.github_mcp_client import GitHubMCPClient


class GitHubActionNode(BaseNode):
    """Dedicated node — builds a title/body from multiple state fields,
    then calls the GitHub MCP client. Doesn't fit the generic AgentNode shape."""

    def __init__(self, github_client: "GitHubMCPClient"):
        self.github_client = github_client

    async def __call__(
        self, state: IncidentState, config: RunnableConfig
    ) -> Dict[str, Any]:
        title = f"[{state['severity_level']}] {state['service_name']} — {state['error_type']}"
        body = state["github_issue_body"]
        severity = state["severity_level"]

        try:
            result = await self.github_client.create_github_issue(
                title=title,
                body=body,
                severity=severity,
            )
            logger.info(f"GitHub issue created: {result.get('issue_url')}")
            return {
                "github_issue_url": result.get("issue_url"),
                "github_issue_number": result.get("issue_number"),
            }
        except Exception as e:
            raise NodeExecutionError(
                message="github_action_node failed", details=str(e)
            ) from e
