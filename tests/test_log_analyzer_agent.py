from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pydantic import ValidationError

from app.agentic_workflow.agents.log_analyzer_agent import LogAnalyzerAgent
from app.core.constant import Constants
from app.core.exception import (
    LLMInitializationError,
    LLMInvocationError,
    PromptFetchError,
)
from app.schemas import LogAnalysisSchema


@pytest.fixture
def mock_llm_factory():

    with patch(
        "app.agentic_workflow.agents.log_analyzer_agent.LLMFactory"
    ) as mock_factory:
        fake_llm = MagicMock()
        mock_factory.create.return_value = fake_llm
        yield fake_llm


@pytest.fixture
def mock_prompt_registry():

    with patch(
        "app.agentic_workflow.agents.log_analyzer_agent.PromptRegistry"
    ) as mock_registry_cls:
        fake_registry = MagicMock()
        mock_registry_cls.return_value = fake_registry
        yield fake_registry


class TestLogAnalyzerInitialization:
    def test_initializes_successfully_when_dependencies_work(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        agent = LogAnalyzerAgent()

        assert agent.llm is not None
        assert agent.prompt is not None

    def test_raises_llm_initialization_error_when_factory_fails(
        self, mock_prompt_registry: Any
    ):

        with patch(
            "app.agentic_workflow.agents.log_analyzer_agent.LLMFactory"
        ) as mock_factory:
            mock_factory.create.side_effect = Exception("model unavailable")

            with pytest.raises(LLMInitializationError):
                LogAnalyzerAgent()

    def test_raises_llm_initialization_error_when_prompt_registry_fails(
        self, mock_llm_factory: Any
    ):

        with patch(
            "app.agentic_workflow.agents.log_analyzer_agent.PromptRegistry"
        ) as mock_registry_cls:
            mock_registry_cls.side_effect = Exception("registry unreachable")

            with pytest.raises(LLMInitializationError):
                LogAnalyzerAgent()


class TestLogAnalyzerHappyPath:
    async def test_returns_structured_response_with_all_fields(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        fake_response = LogAnalysisSchema(
            service_name="payments-api",
            error_type="DatabaseConnectionError",
            stack_trace="psycopg2.OperationalError: connection refused",
            endpoint="/api/v1/checkout",
            occurrence_count=47,
            occurred_at="2026-08-06T14:32:00Z",
        )

        fake_structured_llm = MagicMock()
        mock_llm_factory.with_structured_output.return_value = fake_structured_llm

        fake_chain = MagicMock()
        fake_chain.ainvoke = AsyncMock(return_value=fake_response)

        fake_prompt = mock_prompt_registry.get_prompt.return_value

        fake_prompt.__or__ = MagicMock(return_value=fake_chain)

        agent = LogAnalyzerAgent()

        result = await agent.analyze_logs(raw_payload="some raw log text")

        assert isinstance(result, LogAnalysisSchema)
        assert result.service_name == "payments-api"
        assert result.error_type == "DatabaseConnectionError"
        assert result.stack_trace == "psycopg2.OperationalError: connection refused"
        assert result.endpoint == "/api/v1/checkout"
        assert result.occurrence_count == 47
        assert result.occurred_at == "2026-08-06T14:32:00Z"

    async def test_returns_response_when_all_fields_are_none(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        fake_response = LogAnalysisSchema()

        fake_chain = MagicMock()
        fake_chain.ainvoke = AsyncMock(return_value=fake_response)
        mock_llm_factory.with_structured_output.return_value = MagicMock()
        mock_prompt_registry.get_prompt.return_value.__or__ = MagicMock(
            return_value=fake_chain
        )

        agent = LogAnalyzerAgent()
        result = await agent.analyze_logs(raw_payload="a vague, unclear log line")

        assert isinstance(result, LogAnalysisSchema)
        assert result.service_name is None
        assert result.occurrence_count is None

    async def test_with_structured_output_called_with_correct_schema(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        fake_chain = MagicMock()
        fake_chain.ainvoke = AsyncMock(return_value=LogAnalysisSchema())
        mock_llm_factory.with_structured_output.return_value = MagicMock()
        mock_prompt_registry.get_prompt.return_value.__or__ = MagicMock(
            return_value=fake_chain
        )

        agent = LogAnalyzerAgent()
        await agent.analyze_logs(raw_payload="some raw log text")

        mock_llm_factory.with_structured_output.assert_called_once_with(
            LogAnalysisSchema
        )

    async def test_ainvoke_called_with_correct_payload(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        fake_chain = MagicMock()
        fake_chain.ainvoke = AsyncMock(return_value=LogAnalysisSchema())
        mock_llm_factory.with_structured_output.return_value = MagicMock()
        mock_prompt_registry.get_prompt.return_value.__or__ = MagicMock(
            return_value=fake_chain
        )

        agent = LogAnalyzerAgent()
        await agent.analyze_logs(raw_payload="exact log text here")

        fake_chain.ainvoke.assert_awaited_once_with(
            {"raw_payload": "exact log text here"}
        )


class TestLogAnalyzerAnalyzeLogsFailureCases:
    async def test_raises_llm_invocation_error_when_structured_output_fails(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        mock_llm_factory.with_structured_output.side_effect = Exception(
            "schema not supported by this model"
        )

        agent = LogAnalyzerAgent()

        with pytest.raises(LLMInvocationError):
            await agent.analyze_logs(raw_payload="some raw log text")

    async def test_raises_llm_invocation_error_when_ainvoke_fails(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        fake_chain = MagicMock()
        fake_chain.ainvoke = AsyncMock(side_effect=Exception("request timed out"))

        mock_llm_factory.with_structured_output.return_value = MagicMock()
        mock_prompt_registry.get_prompt.return_value.__or__ = MagicMock(
            return_value=fake_chain
        )

        agent = LogAnalyzerAgent()

        with pytest.raises(LLMInvocationError):
            await agent.analyze_logs(raw_payload="some raw log text")


class TestLogAnalyzerPromptFetch:
    async def test_raises_prompt_fetch_error_when_get_prompt_fails(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        mock_prompt_registry.get_prompt.side_effect = Exception(
            "prompt template not found"
        )

        agent = LogAnalyzerAgent()

        with pytest.raises(PromptFetchError):
            await agent.analyze_logs(raw_payload="some raw log text")

    async def test_get_prompt_called_with_correct_constant(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        fake_chain = MagicMock()
        fake_chain.ainvoke = AsyncMock(return_value=LogAnalysisSchema())
        mock_llm_factory.with_structured_output.return_value = MagicMock()
        mock_prompt_registry.get_prompt.return_value.__or__ = MagicMock(
            return_value=fake_chain
        )

        agent = LogAnalyzerAgent()
        await agent.analyze_logs(raw_payload="some raw log text")

        mock_prompt_registry.get_prompt.assert_called_once_with(
            Constants.LOG_ANALYZER_PROMPT
        )


class TestLogAnalysisSchemaValidation:
    def test_occurrence_count_zero_raises_validation_error(self) -> None:
        with pytest.raises(ValidationError):
            LogAnalysisSchema(occurrence_count=0)

    def test_occurrence_count_none_is_valid(self) -> None:

        schema = LogAnalysisSchema(occurrence_count=None)
        assert schema.occurrence_count is None

    def test_occurrence_count_positive_is_valid(self) -> None:
        schema = LogAnalysisSchema(occurrence_count=1)
        assert schema.occurrence_count == 1
