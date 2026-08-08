from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.agentic_workflow.agents.root_cause_agent import RootCauseAgent
from app.core.exception import LLMInitializationError


@pytest.fixture
def fake_db():
    return AsyncMock()


@pytest.fixture
def fake_embedding_service():
    return MagicMock()


@pytest.fixture
def mock_llm_factory():
    with patch(
        "app.agentic_workflow.agents.root_cause_agent.LLMFactory"
    ) as mock_factory:
        fake_llm = MagicMock()
        mock_factory.create.return_value = fake_llm
        yield fake_llm


@pytest.fixture
def mock_prompt_registry():
    with patch(
        "app.agentic_workflow.agents.root_cause_agent.PromptRegistry"
    ) as mock_prompt_registry:
        fake_registry = MagicMock()
        mock_prompt_registry.return_value = fake_registry
        yield fake_registry


@pytest.fixture
def mock_retrieval_service():

    with patch(
        "app.agentic_workflow.agents.root_cause_agent.RetrievalService"
    ) as mock_service_cls:
        fake_service = MagicMock()
        mock_service_cls.return_value = fake_service
        yield fake_service


class TestRootCauseAgentInitialization:
    def test_initializes_successfully(
        self,
        fake_db: Any,
        fake_embedding_service: Any,
        mock_llm_factory: Any,
        mock_prompt_registry: Any,
        mock_retrieval_service: Any,
    ):
        agent = RootCauseAgent(db=fake_db, embedding_service=fake_embedding_service)

        assert agent.llm is not None
        assert agent.prompt is not None
        assert agent.embedding_service is fake_embedding_service

        assert agent.retrieval_service is not None

    def test_raises_when_llm_factory_fails(
        self,
        fake_db: Any,
        fake_embedding_service: Any,
        mock_prompt_registry: Any,
        mock_retrieval_service: Any,
    ):
        with patch(
            "app.agentic_workflow.agents.root_cause_agent.LLMFactory"
        ) as mock_factory:
            mock_factory.create.side_effect = Exception("model unavailable")

            with pytest.raises(LLMInitializationError):
                RootCauseAgent(db=fake_db, embedding_service=fake_embedding_service)

    def test_raises_when_prompt_registry_fails(
        self,
        fake_db: Any,
        fake_embedding_service: Any,
        mock_llm_factory: Any,
        mock_retrieval_service: Any,
    ):
        with patch(
            "app.agentic_workflow.agents.root_cause_agent.PromptRegistry"
        ) as mock_registry_cls:
            mock_registry_cls.side_effect = Exception("registry unreachable")

            with pytest.raises(LLMInitializationError):
                RootCauseAgent(db=fake_db, embedding_service=fake_embedding_service)

    def test_raises_when_retrieval_service_fails(
        self,
        fake_db: Any,
        fake_embedding_service: Any,
        mock_llm_factory: Any,
        mock_prompt_registry: Any,
    ):

        with patch(
            "app.agentic_workflow.agents.root_cause_agent.RetrievalService"
        ) as mock_service_cls:
            mock_service_cls.side_effect = Exception("invalid db session")

            with pytest.raises(LLMInitializationError):
                RootCauseAgent(db=fake_db, embedding_service=fake_embedding_service)
