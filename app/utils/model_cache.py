from langchain_community.embeddings import HuggingFaceEmbeddings
from functools import lru_cache
from pathlib import Path
import os
from app.core.constant import Constants

MODEL_CACHE_DIR = Path("./model_cache")
MODEL_CACHE_DIR.mkdir(parents=True, exist_ok=True)

os.environ['TRANSFORMERS_CACHE'] = str(MODEL_CACHE_DIR)
os.environ['HF_HOME'] = str(MODEL_CACHE_DIR)

@lru_cache(maxsize=1)
def get_embedding_model():
    print("🔵 Loading BGE embedding model (cached)...")
    
    cache_dir = MODEL_CACHE_DIR / "embedding"
    cache_dir.mkdir(parents=True, exist_ok=True)
    
    return HuggingFaceEmbeddings(
        model_name = Constants.EMBED_MODEL,
        cache_folder = str(cache_dir),
        model_kwargs = {'device': "cpu"},
        encode_kwargs = {'normalize_embeddings': True}
    )  
