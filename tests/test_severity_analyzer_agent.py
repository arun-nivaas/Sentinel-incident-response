from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from app.agentic_workflow.agents.severity_agent import SeverityAgent
from app.core.exception import LLMInitializationError


@pytest.fixture
def mock_llm_factory():
    with patch("app.agentic_workflow.agents.severity_agent.LLMFactory") as mock_factory:
        fake_llm = MagicMock()
        mock_factory.create.return_value = fake_llm
        yield fake_llm


@pytest.fixture
def mock_prompt_registry():
    with patch(
        "app.agentic_workflow.agents.severity_agent.PromptRegistry"
    ) as mock_prompt_registry:
        fake_registry = MagicMock()
        mock_prompt_registry.return_value = fake_registry
        yield fake_registry


class TestSeverityAgentInitialization:
    def test_initializes_successfully_when_dependencies_work(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        agent = SeverityAgent()

        assert agent.llm is not None
        assert agent.prompt is not None

    def test_raises_llm_initialization_error_when_factory_fails(
        self, mock_llm_factory: Any
    ):
        with patch(
            "app.agentic_workflow.agents.severity_agent.LLMFactory"
        ) as mock_factory:
            mock_factory.create.side_effect = Exception("model unavailable")

            with pytest.raises(LLMInitializationError):
                SeverityAgent()

    def test_raises_llm_initialization_error_when_registry_fails(
        self, mock_prompt_registry: Any
    ):
        with patch(
            "app.agentic_workflow.agents.severity_agent.PromptRegistry"
        ) as mock_registry:
            mock_registry.side_effect = Exception("registry unavailable")

            with pytest.raises(LLMInitializationError):
                SeverityAgent()

    # class TestSeverityAnalyzeHappyPath:

    #     @pytest.mark.asyncio
    #     async def test_analyze_severity_happy_path(self, mock_llm_factory:Any, mock_prompt_registry:Any):

    #         fake_response = SeveritySchema()

    #         fake_structured_llm = MagicMock()
    #         mock_llm_factory.with_structured_output.return_value = fake_structured_llm

    #         fake_chain = MagicMock()
    #         fake_chain.ainvoke = AsyncMock(return_value=fake_response)

    #         fake_prompt = mock_prompt_registry.get_prompt.return_value

    #         fake_prompt.__or__ = MagicMock(return_value=fake_chain)

    #         agent = SeverityAgent()

    #         result = await agent.analyze_severity(raw_payload="some raw log text")

    #         assert isinstance(result, SeveritySchema)
    #         assert result.severity == "high"
    #         assert result.error_type == "DatabaseConnectionError"
    #         assert result.stack_trace == "psycopg2.OperationalError: connection refused"
    #         assert result.endpoint == "/api/v1/checkout"
    #         assert result.occurrence_count == 47
    #         assert result.occurred_at == "2026-08-06T14:32:00Z"
