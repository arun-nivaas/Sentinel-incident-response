from app.core.exception.base_exception import SentinelException


class LLMInitializationError(SentinelException):
    def __init__(
        self, message: str = "Failed to initialize LLM", details: str | None = None
    ):
        super().__init__(
            message, code="LLM_INITIALIZATION_ERROR", status_code=503, details=details
        )


class LLMInvocationError(SentinelException):
    def __init__(
        self, message: str = "LLM invocation failed", details: str | None = None
    ):
        super().__init__(
            message, code="LLM_INVOCATION_ERROR", status_code=502, details=details
        )


class EmbeddingServiceError(SentinelException):
    def __init__(
        self, message: str = "Embedding service error", details: str | None = None
    ):
        super().__init__(
            message, code="EMBEDDING_ERROR", status_code=503, details=details
        )


class PromptFetchError(SentinelException):
    def __init__(
        self, message: str = "Failed to fetch prompt", details: str | None = None
    ):
        super().__init__(
            message, code="PROMPT_FETCH_ERROR", status_code=503, details=details
        )
