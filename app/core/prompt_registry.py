from langsmith import Client
from functools import lru_cache
from app.core.logger import logger
from app.core.settings import settings
from app.core.exception import PromptFetchError

class PromptRegistry:
    def __init__(self) -> None:
        self.client = Client(api_key=settings.langsmith_api_key,workspace_id=settings.langsmith_workspace_id)

    def get_prompt(self, prompt_name: str):
        return _cached_pull(self.client, prompt_name)

@lru_cache(maxsize=None)
def _cached_pull(client: Client, prompt_name: str):
    try:
        return client.pull_prompt(prompt_name)
    except Exception as e:
        logger.error(f"Failed to pull prompt '{prompt_name}' from LangSmith: {e}")
        raise PromptFetchError(message = f"Could not load prompt '{prompt_name}' from LangSmith",details=str(e)) from e

