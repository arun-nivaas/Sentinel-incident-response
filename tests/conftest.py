import os
from pathlib import Path

from dotenv import load_dotenv

env_path = Path(__file__).parent.parent / ".env.test"
print(f"Looking for .env.test at: {env_path}")
print(f"File exists: {env_path.exists()}")

loaded = load_dotenv(env_path, override=True)
print(f"load_dotenv succeeded: {loaded}")
print(f"DATABASE_URL after loading: {os.getenv('DATABASE_URL')}")
