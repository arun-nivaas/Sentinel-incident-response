from typing import Final


class Constants:
    GEMINI_3_1: Final[str] = "gemini-3.1-flash-lite"
    GEMINI_3_5: Final[str] = "gemini-3.5-flash"
    EMBED_MODEL: Final[str] = "BAAI/bge-base-en-v1.5"

    API_V1: Final[str] = "/api/v1"
    HEALTH: str = "/health"
    HEALTH_TAG: str = "Health"
    LIVE: str = "/live"
    READY: str = "/ready"

    LOG_ANALYZER_AGENT: str = "log_analyzer"
    LOG_ANALYZER_PROMPT: str = "sentinel-log-analyzer-new"

    ROOT_CAUSE_AGENT: str = "root_cause"
    ROOT_CAUSE_PROMPT: str = "sentinel-rootcause-analyzer-new"

    SEVERITY_AGENT: str = "severity"
    SEVERITY_PROMPT: str = "sentinel-severity-analyzer-new"

    REMEDIATION_AGENT: str = "remediation"
    REMEDIATION_PROMPT: str = "sentinel-remediation-analyzer-new"
