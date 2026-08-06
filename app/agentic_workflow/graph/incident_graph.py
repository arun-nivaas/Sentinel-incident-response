from langgraph.graph import END, StateGraph  # type: ignore

from app.agentic_workflow.agents.log_analyzer_agent import LogAnalyzerAgent
from app.agentic_workflow.agents.remediation_agent import RemediationAgent
from app.agentic_workflow.agents.severity_agent import SeverityAgent
from app.agentic_workflow.nodes.agent_node import AgentNode
from app.agentic_workflow.nodes.github_action_node import GitHubActionNode
from app.agentic_workflow.nodes.root_cause_node import RootCauseNode
from app.agentic_workflow.state.incident_state import IncidentState
from app.mcp_client.github_mcp_client import GitHubMCPClient

MAX_ROOT_CAUSE_RETRIES = 1


def route_after_root_cause(state: IncidentState) -> str:
    confidence = state.get("root_cause_confidence")
    grounded = state.get("rag_grounded", False)
    retry_count = state.get("root_cause_retry_count", 0) or 0

    if (
        confidence is not None
        and confidence < 0.4
        and not grounded
        and retry_count <= MAX_ROOT_CAUSE_RETRIES
    ):
        return "retry"
    return "continue"


class IncidentGraphBuilder:
    def __init__(self):
        self._graph = StateGraph(IncidentState)
        self.log_analyzer_node = AgentNode(LogAnalyzerAgent(), "analyze_logs")
        self.root_cause_node = RootCauseNode()
        self.severity_node = AgentNode(SeverityAgent(), "analyze_severity")
        self.remediation_node = AgentNode(RemediationAgent(), "analyze_remediation")
        self.github_action_node = GitHubActionNode(GitHubMCPClient())
        self._register_nodes()
        self._register_edges()

    def _register_nodes(self) -> None:
        self._graph.add_node("log_analyzer", self.log_analyzer_node)  # type: ignore
        self._graph.add_node("root_cause", self.root_cause_node)  # type: ignore
        self._graph.add_node("severity", self.severity_node)  # type: ignore
        self._graph.add_node("remediation", self.remediation_node)  # type: ignore
        self._graph.add_node("github_action", self.github_action_node)  # type: ignore

    def _register_edges(self) -> None:
        self._graph.set_entry_point("log_analyzer")
        self._graph.add_edge("log_analyzer", "root_cause")
        self._graph.add_conditional_edges(
            "root_cause",
            route_after_root_cause,
            {"retry": "root_cause", "continue": "severity"},
        )
        self._graph.add_edge("severity", "remediation")
        self._graph.add_edge("remediation", "github_action")
        self._graph.add_edge("github_action", END)

    def build(self):
        return self._graph.compile()  # type: ignore


incident_graph = IncidentGraphBuilder().build()
