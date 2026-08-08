from time import perf_counter
from typing import Any, Dict, Optional

from langsmith import traceable  # type:ignore
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constant import Constants
from app.core.enums import ModelType
from app.core.exception import (
    EmbeddingServiceError,
    LLMInitializationError,
    LLMInvocationError,
    PromptFetchError,
    RetrievalServiceError,
)
from app.core.logger import logger
from app.core.prompt_registry import PromptRegistry
from app.llm.llm_factory import LLMFactory
from app.schemas import RootCauseSchema
from app.service.embedding_service import EmbeddingService
from app.service.retrieval_service import RetrievalService
from app.utils.response_log import response_logger


class RootCauseAgent:
    def __init__(self, db: AsyncSession, embedding_service: EmbeddingService):
        try:
            self.llm = LLMFactory.create(ModelType.REASONING)
            self.prompt = PromptRegistry()
            self.embedding_service = embedding_service
            self.retrieval_service = RetrievalService(db)
        except Exception as e:
            raise LLMInitializationError(
                message=f"Unable to initialize Root cause LLM: {Constants.GEMINI_3_5}",
                details=str(e),
            ) from e

    def _build_context(self, matches: list[Dict[str, Any]]) -> str:
        if not matches:
            return "No sufficiently similar past incidents found in the knowledge base."
        return "\n\n".join(
            f"- Past incident ({m['postmortem'].service_name}, {m['postmortem'].error_type}, "
            f"similarity distance {m['distance']:.3f}): {m['postmortem'].summary}"
            for m in matches
        )

    @traceable(name=Constants.ROOT_CAUSE_AGENT, tags=["root-cause"])
    async def analyze_root_cause(
        self,
        service_name: Optional[str],
        error_type: Optional[str],
        stack_trace: Optional[str],
        endpoint: Optional[str],
        occurrence_count: Optional[int],
        recurrence_count: Optional[int] = None,
        broad_retrieval: bool = False,
    ) -> Dict[str, Any]:
        total_start = perf_counter()
        try:
            query_text = (
                f"{error_type or ''} in {service_name or ''}: {stack_trace or ''}"
            )
            embedding_start = perf_counter()
            query_embedding = self.embedding_service.embed_text(query_text)
            embedding_time = perf_counter() - embedding_start
        except Exception as e:
            raise EmbeddingServiceError(
                message="Failed to embed root-cause query text", details=str(e)
            ) from e
        try:
            retrieval_start = perf_counter()
            matches = await self.retrieval_service.find_similar_postmortems(
                query_embedding, top_k=2, broad=broad_retrieval
            )
            retrieval_time = perf_counter() - retrieval_start
        except Exception as e:
            raise RetrievalServiceError(
                message="Failed to retrieve similar postmortems", details=str(e)
            ) from e

        context_start = perf_counter()
        retrieved_context = self._build_context(matches)
        context_time = perf_counter() - context_start
        grounded = len(matches) > 0

        try:
            prompt_fetch = perf_counter()
            prompt = self.prompt.get_prompt(Constants.ROOT_CAUSE_PROMPT)
            prompt_time = perf_counter() - prompt_fetch
        except Exception as e:
            raise PromptFetchError(
                message="Failed to fetch Rootcause prompt", details=str(e)
            ) from e
        try:
            llm_start = perf_counter()
            structured_llm: Any = self.llm.with_structured_output(RootCauseSchema)  # type: ignore
            chain = prompt | structured_llm

            response: RootCauseSchema = await chain.ainvoke(
                {
                    "service_name": service_name or "unknown",
                    "error_type": error_type or "unknown",
                    "stack_trace": stack_trace or "not available",
                    "endpoint": endpoint or "unknown",
                    "occurrence_count": occurrence_count or "unknown",
                    "recurrence_count": recurrence_count or "unknown",
                    "retrieved_context": retrieved_context,
                }
            )

            logger.debug(f"Root Cause Response (grounded={grounded}): {response}")
            llm_time = perf_counter() - llm_start

            total_time = perf_counter() - total_start

            logger.info(f"""
                        ===== Root Cause Agent =====
                        Prompt Fetch   : {prompt_time:.3f}s
                        Embedding      : {embedding_time:.3f}s
                        Retrieval      : {retrieval_time:.3f}s
                        context        : {context_time:.3f}s
                        LLM            : {llm_time:.3f}s
                        Total          : {total_time:.3f}s
                        ============================
                    """)

            response_logger().log(
                agent_name="RootCauseAgent",
                input_data={
                    "service_name": service_name or "unknown",
                    "error_type": error_type or "unknown",
                    "stack_trace": stack_trace or "not available",
                    "endpoint": endpoint or "unknown",
                    "occurrence_count": occurrence_count or "unknown",
                    "recurrence_count": recurrence_count or "unknown",
                    "retrieved_context": retrieved_context,
                },
                output_data=response.model_dump(),
                latency_seconds={
                    "Prompt Fetch": round(prompt_time, 3),
                    "Embedding": round(embedding_time, 3),
                    "Retrieval": round(retrieval_time, 3),
                    "Context": round(context_time, 3),
                    "LLM": round(llm_time, 3),
                    "Total": round(total_time, 3),
                },
            )

            return {
                "root_cause_hypothesis": response.root_cause_hypothesis,
                "root_cause_confidence": response.root_cause_confidence,
                "rag_grounded": grounded,
            }

        except Exception as e:
            response_logger().log(
                agent_name="RootCauseAgent",
                input_data={
                    "service_name": service_name or "unknown",
                    "error_type": error_type or "unknown",
                    "stack_trace": stack_trace or "not available",
                },
                output_data=None,
                error=str(e),
            )
            logger.error("LLM invocation failed for root cause analysis", exc_info=True)
            raise LLMInvocationError(
                message=f"Failed to invoke Root cause LLM: {Constants.GEMINI_3_5}",
                details=str(e),
            ) from e
