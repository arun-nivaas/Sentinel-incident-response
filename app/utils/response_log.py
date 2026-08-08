from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Dict


class ResponseLogger:
    def __init__(self, log_dir: str = "logs/agent_responses") -> None:

        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def _log_file_path(self) -> Path:

        date_str = datetime.now(UTC).strftime("%Y-%m-%d")
        return self.log_dir / f"{date_str}.jsonl"

    def log(
        self,
        agent_name: str,
        input_data: dict[str, Any],
        output_data: dict[str, Any] | None,
        latency_seconds: dict[str, Any] | None = None,
        error: str | None = None,
    ) -> None:

        entry: Dict[str, Any] = {
            "timestamp": datetime.now(UTC).isoformat(),
            "agent_name": agent_name,
            "input": input_data,
            "output": output_data,
            "latency_seconds": latency_seconds,
            "error": error,
            "status": "error" if error else "success",
        }

        with open(self._log_file_path(), "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")


def response_logger() -> ResponseLogger:
    return ResponseLogger()
