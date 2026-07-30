from app.core.exception.base_exception import SentinelException


class GitHubClientError(SentinelException):
    def __init__(
        self, message: str = "GitHub operation failed", details: str | None = None
    ):
        super().__init__(
            message, code="GITHUB_CLIENT_ERROR", status_code=502, details=details
        )


class GitHubMCPClientError(SentinelException):
    def __init__(
        self, message: str = "GitHub MCP call failed", details: str | None = None
    ):
        super().__init__(
            message, code="GITHUB_MCP_ERROR", status_code=502, details=details
        )
