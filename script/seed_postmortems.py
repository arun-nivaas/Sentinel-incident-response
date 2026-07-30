import asyncio
import json
from pathlib import Path
from typing import Any, Dict

from dotenv import load_dotenv
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core.settings import settings
from app.models.postmortem import Postmortem
from app.service.embedding_service import EmbeddingService

load_dotenv()

DATA_FILE = Path(__file__).resolve().parents[1] / "postmortems.json"


def load_postmortems() -> list[Dict[str, Any]]:
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


async def seed():
    engine = create_async_engine(settings.database_url)
    async_session_factory = async_sessionmaker(engine, expire_on_commit=False)
    embedding_service = EmbeddingService()

    async with async_session_factory() as db:
        try:
            result = await db.execute(select(func.count()).select_from(Postmortem))
            existing_count = result.scalar()

            if existing_count and existing_count > 0:
                print(
                    f"Postmortems table already has {existing_count} rows. Skipping seed."
                )
                return

            postmortems = load_postmortems()

            for pm in postmortems:
                vector = embedding_service.embed_text(pm["summary"])
                record = Postmortem(
                    service_name=pm["service_name"],
                    error_type=pm["error_type"],
                    summary=pm["summary"],
                    embedding=vector,
                )
                db.add(record)
                print(f"Seeded: {pm['service_name']} — {pm['error_type']}")

            await db.commit()
            print(f"\nSeeded {len(postmortems)} postmortems successfully.")

        except Exception:
            await db.rollback()
            raise

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed())
