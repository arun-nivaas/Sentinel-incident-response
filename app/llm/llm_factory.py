from typing import ClassVar

from langchain_google_genai import ChatGoogleGenerativeAI

from app.core.enums import ModelType
from app.core.exception import LLMInitializationError
from app.llm.base_llm import BaseLLMCreator
from app.llm.llm_provider import LiteLLMCreator, ReasoningLLMCreator


class LLMFactory:
    _creator: ClassVar[dict[ModelType, BaseLLMCreator]] = {
        ModelType.LITE: LiteLLMCreator(),
        ModelType.REASONING: ReasoningLLMCreator(),
    }

    @classmethod
    def create(
        cls,
        model_type: ModelType,
        temperature: float = 0,
        max_output_tokens: int = 1000,
    ) -> ChatGoogleGenerativeAI:
        creator = cls._creator.get(model_type)
        if not creator:
            raise LLMInitializationError(
                message=f"Unsupported model type: {model_type}",
                details=f"Available types: {list(cls._creator)}",
            )
        return creator.create(
            temperature=temperature, max_output_tokens=max_output_tokens
        )
