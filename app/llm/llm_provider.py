from app.llm.base_llm import BaseLLMCreator
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.constant import Constants
from app.core.settings import settings
from pydantic  import SecretStr

class LiteLLMCreator(BaseLLMCreator):
    def create(self,temperature:float = 0,max_output_tokens:int = 1000) -> ChatGoogleGenerativeAI:
        return ChatGoogleGenerativeAI(
                        model = Constants.GEMINI_3_1,
                        temperature = temperature,
                        max_output_tokens = max_output_tokens,
                        api_key = SecretStr(settings.google_api_key)
                        ) 

class ReasoningLLMCreator(BaseLLMCreator):
    def create(self,temperature:float = 0,max_output_tokens:int = 1000) -> ChatGoogleGenerativeAI:
            return ChatGoogleGenerativeAI(
                            model = Constants.GEMINI_3_5,
                            temperature = temperature,
                            max_output_tokens = max_output_tokens,
                            api_key = SecretStr(settings.google_api_key)
                            ) 