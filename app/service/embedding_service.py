# app/services/embedding_service.py
import time
from functools import lru_cache

from app.core.exception import EmbeddingServiceError
from app.core.logger import logger
from app.utils.model_cache import get_embedding_model


class EmbeddingService:
    def __init__(self):
        try:
            t0 = time.time()
            self.model = get_embedding_model()
            t1 = time.time()
            logger.info(f"Embedding model ready in {t1 - t0:.3f}s")
        except Exception as e:
            logger.error(f"Failed to initialize embedding model: {e}")
            raise EmbeddingServiceError("Could not initialize embedding service") from e

    def embed_text(self, text: str) -> list[float]:
        if not text or not text.strip():
            raise EmbeddingServiceError("Cannot embed empty text")
        try:
            t0 = time.time()
            embedding = self.model.embed_query(text)
            t1 = time.time()
            logger.debug(f"Embedded text ({len(text)} chars) in {t1 - t0:.3f}s")
            return embedding
        except Exception as e:
            logger.error(f"Embedding failed for text of length {len(text)}: {e}")
            raise EmbeddingServiceError("Failed to generate embedding") from e


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()
