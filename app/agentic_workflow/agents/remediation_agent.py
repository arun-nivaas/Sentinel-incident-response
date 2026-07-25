from pydantic import SecretStr
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.exception import LLMInvocationError, LLMInitializationError
from app.core.constant import Constants
from app.schemas import RemediationSchema
from typing import Optional,Any
import os
from app.core.logger import logger
from langsmith import traceable # type:ignore
from app.core.prompt_registry import PromptRegistry
from time import perf_counter

class RemediationAgent:
    def __init__(self):
        try:
              self.llm = ChatGoogleGenerativeAI(
                model = Constants.GEMINI_3_1,
                temperature = 0,
                max_output_tokens = 1000,
                api_key = SecretStr(os.getenv("GOOGLE_API_KEY") or ""),
            ) 
              self.prompt = PromptRegistry()
        except Exception as e:
            raise LLMInitializationError(message=f"Unable to initialize {Constants.GEMINI_3_5} LLM",details=str(e)) from e
        
    @traceable(name="remediation", tags=["remediation"])  
    async def analyze_remediation(self,service_name: Optional[str],error_type: Optional[str],
        stack_trace: Optional[str],
        endpoint: Optional[str],
        occurrence_count: Optional[int],
        root_cause_hypothesis: Optional[str],
        root_cause_confidence: Optional[str],
        severity_level: Optional[str],
        severity_reasoning: Optional[str],
        severity_confidence: Optional[str]) -> RemediationSchema:
        total_start = perf_counter()
        try:
            prompt_fetch = perf_counter()
            prompt = self.prompt.get_prompt("sentinel-remediation-analyzer")
            prompt_time = perf_counter()-prompt_fetch

            llm_start = perf_counter()
            structured_llm: Any = self.llm.with_structured_output(RemediationSchema) #type:ignore
            chain = prompt | structured_llm
            response: RemediationSchema = await chain.ainvoke({
                "service_name": service_name or "unknown",
                "error_type": error_type or "unknown",
                "stack_trace": stack_trace or "not available",
                "endpoint": endpoint or "unknown",
                "occurrence_count": occurrence_count or "unknown",
                "root_cause_hypothesis": root_cause_hypothesis or "not available",
                "root_cause_confidence": root_cause_confidence or "unknown",
                "severity_level": severity_level or "unknown",
                "severity_reasoning": severity_reasoning or "not available",
                "severity_confidence": severity_confidence or "unknown",
            })
            logger.debug(f"Remediation Response: {response}")
            llm_time = perf_counter()-llm_start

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
            return response

        except Exception as e:
            raise LLMInvocationError(message = f"Failed to invoke {Constants.GEMINI_3_1}", details = str(e)) from e