from abc import ABC, abstractmethod

from langchain_google_genai import ChatGoogleGenerativeAI


class BaseLLMCreator(ABC):
    @abstractmethod
    def create(
        self, temperature: float = 0, max_output_tokens: int = 1000
    ) -> ChatGoogleGenerativeAI:
        pass
