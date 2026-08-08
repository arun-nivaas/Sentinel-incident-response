from time import perf_counter
from typing import Any, Literal, Optional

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
from app.schemas import RemediationSchema
from app.utils.response_log import response_logger


class RemediationAgent:
    def __init__(self):
        try:
            self.llm = LLMFactory.create(ModelType.LITE)
            self.prompt = PromptRegistry()
        except Exception as e:
            raise LLMInitializationError(
                message=f"Unable to initialize Remediation LLM: {Constants.GEMINI_3_1}",
                details=str(e),
            ) from e

    @traceable(name=Constants.REMEDIATION_AGENT, tags=[Constants.REMEDIATION_AGENT])
    async def analyze_remediation(
        self,
        service_name: Optional[str],
        error_type: Optional[str],
        stack_trace: Optional[str],
        endpoint: Optional[str],
        occurrence_count: Optional[int],
        root_cause_hypothesis: str,
        root_cause_confidence: float,
        severity_level: Literal["P1", "P2", "P3", "P4"],
        severity_reasoning: str,
        severity_confidence: float,
    ) -> RemediationSchema:
        total_start = perf_counter()

        try:
            prompt_fetch = perf_counter()
            prompt = self.prompt.get_prompt(Constants.REMEDIATION_PROMPT)
            prompt_time = perf_counter() - prompt_fetch
        except Exception as e:
            raise PromptFetchError(
                message="Failed to fetch log-analyzer prompt", details=str(e)
            ) from e

        try:
            llm_start = perf_counter()
            structured_llm: Any = self.llm.with_structured_output(RemediationSchema)  # type:ignore
            chain = prompt | structured_llm
            response: RemediationSchema = await chain.ainvoke(
                {
                    "service_name": service_name or "unknown",
                    "error_type": error_type or "unknown",
                    "stack_trace": stack_trace or "not available",
                    "endpoint": endpoint or "unknown",
                    "occurrence_count": occurrence_count or "unknown",
                    "root_cause_hypothesis": root_cause_hypothesis,
                    "root_cause_confidence": root_cause_confidence,
                    "severity_level": severity_level,
                    "severity_reasoning": severity_reasoning,
                    "severity_confidence": severity_confidence,
                }
            )
            logger.debug(f"Remediation Response: {response}")
            llm_time = perf_counter() - llm_start

            total_time = perf_counter() - total_start

            logger.info(
                f"""
                            ===== Remediation Agent =====
                            Prompt Fetch : {prompt_time:.3f}s
                            LLM Call     : {llm_time:.3f}s
                            Total        : {total_time:.3f}s
                            ==========================
                            """
            )

            response_logger().log(
                agent_name="RemediationAgent",
                input_data={
                    "service_name": service_name or "unknown",
                    "error_type": error_type or "unknown",
                    "endpoint": endpoint or "unknown",
                    "occurrence_count": occurrence_count or "unknown",
                    "stack_trace": stack_trace or "not available",
                    "root_cause_hypothesis": root_cause_hypothesis,
                    "root_cause_confidence": root_cause_confidence,
                    "severity_level": severity_level,
                    "severity_reasoning": severity_reasoning,
                    "severity_confidence": severity_confidence,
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
                agent_name="RemediationAgent",
                input_data={
                    "service_name": service_name or "unknown",
                    "error_type": error_type or "unknown",
                    "endpoint": endpoint or "unknown",
                    "occurrence_count": occurrence_count or "unknown",
                    "stack_trace": stack_trace or "not available",
                    "root_cause_hypothesis": root_cause_hypothesis,
                    "root_cause_confidence": root_cause_confidence,
                    "severity_level": severity_level,
                    "severity_reasoning": severity_reasoning,
                    "severity_confidence": severity_confidence,
                },
                output_data=None,
                error=str(e),
            )
            raise LLMInvocationError(
                message=f"Failed to invoke Remediation LLM: {Constants.GEMINI_3_1}",
                details=str(e),
            ) from e
