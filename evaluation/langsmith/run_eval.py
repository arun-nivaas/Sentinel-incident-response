import asyncio

from langsmith.evaluation import aevaluate
from typing import Any, Dict

from app.agentic_workflow.agents.log_analyzer_agent import LogAnalyzerAgent
from evaluation.langsmith.evaluators import (
    field_accuracy_evaluator,
    schema_validity_evaluator,
  
)
from dotenv import load_dotenv

load_dotenv()

DATASET_NAME = "log-analyzer-golden-v1"


async def target(inputs: Dict[str, Any]) -> Dict[str, Any]:
    agent = LogAnalyzerAgent()
    result = await agent.analyze_logs(raw_payload=inputs["raw_payload"])
    return result.model_dump()


async def main():
    results = await aevaluate(
        target,
        data=DATASET_NAME,
        evaluators=[
            field_accuracy_evaluator,
            schema_validity_evaluator,
        ],
        experiment_prefix="log-analyzer-eval",
        max_concurrency=2,
    )
    print(results)


if __name__ == "__main__":
    asyncio.run(main())
