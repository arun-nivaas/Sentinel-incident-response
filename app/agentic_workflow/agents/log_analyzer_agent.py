from langchain_core.runnables import Runnable
from langchain_core.language_models import LanguageModelInput
from app.schemas import LogAnalysisSchema
from app.llm.llm_factory import LLMFactory
from app.core.exception import LLMInvocationError,LLMInitializationError
from app.core.constant import Constants
from app.core.logger import logger
from langsmith import traceable # type:ignore
from app.core.prompt_registry import PromptRegistry
from time import perf_counter
from app.core.enums import ModelType


class LogAnalyzerAgent:
    def __init__(self):
        try:
              self.llm = LLMFactory.create(ModelType.LITE)
              self.prompt = PromptRegistry()
        except Exception as e:
            raise LLMInitializationError(message=f"Unable to initialize {Constants.GEMINI_3_5} LLM",details=str(e)) from e

    @traceable(name="log_analyzer", tags=["log-analyzer"])
    async def analyze_logs(self, raw_payload: str):
        total_start = perf_counter()
        try:
            prompt_fetch = perf_counter()
            prompt = self.prompt.get_prompt("sentinel-log-analyzer")
            prompt_time = perf_counter()-prompt_fetch

            llm_start = perf_counter()
            structured_llm: Runnable[LanguageModelInput, LogAnalysisSchema] = self.llm.with_structured_output(LogAnalysisSchema) #type: ignore
            chain = prompt | structured_llm  # type: ignore
            response = await chain.ainvoke({"raw_payload": raw_payload})  # type: ignore

            logger.debug(f"Log Analysis Response: {response}")
            llm_time = perf_counter()-llm_start
            total_time = perf_counter() - total_start


            logger.info(
                            f"""
                            ===== LogAnalyzer Agent =====
                            Prompt Fetch : {prompt_time:.3f}s
                            LLM Call     : {llm_time:.3f}s
                            Total        : {total_time:.3f}s
                            ==========================
                            """
                        )

            return response  # type: ignore 
            

        except Exception as e:
            raise LLMInvocationError(message = f"Failed to invoke {Constants.GEMINI_3_1}", details = str(e)) from e