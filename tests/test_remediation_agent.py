from typing import Any
from unittest.mock import MagicMock, patch

import pytest

from app.agentic_workflow.agents.remediation_agent import RemediationAgent
from app.core.exception import LLMInitializationError


@pytest.fixture
def mock_llm_factory():
    with patch(
        "app.agentic_workflow.agents.remediation_agent.LLMFactory"
    ) as mock_factory:
        fake_llm = MagicMock()
        mock_factory.create.return_value = fake_llm
        yield fake_llm


@pytest.fixture
def mock_prompt_registry():
    with patch(
        "app.agentic_workflow.agents.remediation_agent.PromptRegistry"
    ) as mock_prompt_registry:
        fake_registry = MagicMock()
        mock_prompt_registry.return_value = fake_registry
        yield fake_registry


class TestRemediationAgentInitialization:
    def test_initializes_successfully_when_dependencies_work(
        self, mock_llm_factory: Any, mock_prompt_registry: Any
    ):

        agent = RemediationAgent()

        assert agent.llm is not None
        assert agent.prompt is not None

    def test_raises_llm_initialization_error_when_factory_fails(
        self, mock_llm_factory: Any
    ):
        with patch(
            "app.agentic_workflow.agents.remediation_agent.LLMFactory"
        ) as mock_factory:
            mock_factory.create.side_effect = Exception("model unavailable")

            with pytest.raises(LLMInitializationError):
                RemediationAgent()

    def test_raises_llm_initialization_error_when_registry_fails(
        self, mock_prompt_registry: Any
    ):
        with patch(
            "app.agentic_workflow.agents.remediation_agent.PromptRegistry"
        ) as mock_registry:
            mock_registry.side_effect = Exception("registry unavailable")

            with pytest.raises(LLMInitializationError):
                RemediationAgent()
