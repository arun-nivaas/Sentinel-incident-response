from app.core.exception.base_exception import SentinelException


class NodeExecutionError(SentinelException):
    def __init__(
        self, message: str = "Graph node execution failed", details: str | None = None
    ):
        super().__init__(
            message, code="NODE_EXECUTION_ERROR", status_code=500, details=details
        )
