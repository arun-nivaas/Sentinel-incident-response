from time import perf_counter
from typing import Any, Optional

from langsmith import traceable  # type: ignore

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
from app.schemas import SeveritySchema
from app.utils.response_log import response_logger


class SeverityAgent:
    def __init__(self):

        try:
            self.llm = LLMFactory.create(ModelType.REASONING)
            self.prompt = PromptRegistry()

        except Exception as e:
            raise LLMInitializationError(
                message=f"Unable to initialize Severity LLM: {Constants.GEMINI_3_5}",
                details=str(e),
            ) from e

    @traceable(name=Constants.SEVERITY_AGENT, tags=[Constants.SEVERITY_AGENT])
    async def analyze_severity(
        self,
        service_name: Optional[str],
        error_type: Optional[str],
        endpoint: Optional[str],
        occurrence_count: Optional[int],
        root_cause_hypothesis: str,
    ) -> SeveritySchema:
        total_start = perf_counter()

        try:
            prompt_fetch = perf_counter()
            prompt = self.prompt.get_prompt(Constants.SEVERITY_PROMPT)
            prompt_time = perf_counter() - prompt_fetch
            structured_llm: Any = self.llm.with_structured_output(SeveritySchema)  # type: ignore
        except Exception as e:
            raise PromptFetchError(
                message="Failed to fetch Severity prompt", details=str(e)
            ) from e

        try:
            llm_start = perf_counter()
            chain = prompt | structured_llm
            response: SeveritySchema = await chain.ainvoke(
                {
                    "service_name": service_name or "unknown",
                    "error_type": error_type or "unknown",
                    "endpoint": endpoint or "unknown",
                    "occurrence_count": occurrence_count or "unknown",
                    "root_cause_hypothesis": root_cause_hypothesis,
                }
            )

            logger.debug(f"Severity Response: {response}")
            llm_time = perf_counter() - llm_start
            total_time = perf_counter() - total_start

            logger.info(
                f"""
                            ===== Severity Agent =====
                            Prompt Fetch : {prompt_time:.3f}s
                            LLM Call     : {llm_time:.3f}s
                            Total        : {total_time:.3f}s
                            ==========================
                            """
            )

            response_logger().log(
                agent_name="SeverityAgent",
                input_data={
                    "service_name": service_name or "unknown",
                    "error_type": error_type or "unknown",
                    "endpoint": endpoint or "unknown",
                    "occurrence_count": occurrence_count or "unknown",
                    "root_cause_hypothesis": root_cause_hypothesis,
                },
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
                agent_name="SeverityAgent",
                input_data={
                    "service_name": service_name or "unknown",
                    "error_type": error_type or "unknown",
                    "endpoint": endpoint or "unknown",
                    "occurrence_count": occurrence_count or "unknown",
                    "root_cause_hypothesis": root_cause_hypothesis,
                },
                output_data=None,
                error=str(e),
            )
            raise LLMInvocationError(
                message=f"Failed to invoke Severity LLM: {Constants.GEMINI_3_5}",
                details=str(e),
            ) from e
