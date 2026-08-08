from time import perf_counter

from langchain_core.language_models import LanguageModelInput
from langchain_core.runnables import Runnable
from langsmith import traceable  # type:ignore

from app.core.constant import Constants
from app.core.enums import ModelType
from app.core.exception import (
    LLMInitializationError,
    LLMInvocationError,
    PromptFetchError,
)
from app.core.logger import logger
from app.core.prompt_registry import PromptRegistry
from app.llm.llm_factory import LLMFactory
from app.schemas import LogAnalysisSchema
from app.utils.response_log import response_logger


class LogAnalyzerAgent:
    def __init__(self):
        try:
            self.llm = LLMFactory.create(ModelType.LITE)
            self.prompt = PromptRegistry()
        except Exception as e:
            raise LLMInitializationError(
                message=f"Unable to initialize LogAnalyzer LLM: {Constants.GEMINI_3_1}",
                details=str(e),
            ) from e

    @traceable(name=Constants.LOG_ANALYZER_AGENT, tags=[Constants.LOG_ANALYZER_AGENT])
    async def analyze_logs(self, raw_payload: str):
        total_start = perf_counter()

        try:
            prompt_fetch = perf_counter()
            prompt = self.prompt.get_prompt(Constants.LOG_ANALYZER_PROMPT)
            prompt_time = perf_counter() - prompt_fetch
        except Exception as e:
            raise PromptFetchError(
                message="Failed to fetch log-analyzer prompt", details=str(e)
            ) from e

        try:
            llm_start = perf_counter()
            structured_llm: Runnable[LanguageModelInput, LogAnalysisSchema] = (  # type: ignore
                self.llm.with_structured_output(LogAnalysisSchema)  # type: ignore
            )
            chain = prompt | structured_llm  # type: ignore
            response = await chain.ainvoke({"raw_payload": raw_payload})  # type: ignore

            logger.debug(f"Log Analysis Response: {response}")
            llm_time = perf_counter() - llm_start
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

            response_logger().log(
                agent_name="LogAnalyzerAgent",
                input_data={"raw_payload": raw_payload},
                output_data=response.model_dump(),
                latency_seconds={
                    "Prompt Fetch": round(prompt_time, 3),
                    "LLM Call": round(llm_time, 3),
                    "Total": round(total_time, 3),
                },
            )

            return response

        except Exception as e:
            response_logger().log(
                agent_name="LogAnalyzerAgent",
                input_data={"raw_payload": raw_payload},
                output_data=None,
                error=str(e),
            )
            raise LLMInvocationError(
                message=f"Failed to invoke LogAnalyzer LLM: {Constants.GEMINI_3_1}",
                details=str(e),
            ) from e
