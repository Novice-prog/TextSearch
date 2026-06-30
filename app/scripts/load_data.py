import ast
import asyncio
import csv
import sys
from datetime import datetime

from elasticsearch.helpers import async_bulk
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from app.config import settings
from app.db.database import async_session, engine, init_models
from app.db.models import Document
from app.services.elastic import es, init_index

batch_size = 500


def parse_rubrics(raw: str) -> list[str]:
    raw = (raw or "").strip()
    if not raw:
        return []
    try:
        value = ast.literal_eval(raw)
        if isinstance(value, list):
            return [str(item) for item in value]
    except (ValueError, SyntaxError):
        pass
    return [part.strip() for part in raw.split(",") if part.strip()]


def parse_date(raw: str) -> datetime:
    raw = (raw or "").strip()
    return datetime.strptime(raw, "%Y-%m-%d %H:%M:%S")


def read_rows(path: str) -> list[dict]:
    rows = []
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=1):
            rows.append(
                {
                    "id": str(i),
                    "rubrics": parse_rubrics(row["rubrics"]),
                    "text": row["text"],
                    "created_date": parse_date(row["created_date"]),
                }
            )
    return rows


def _insert_stmt(values: list[dict]):
    if engine.dialect.name == "postgresql":
        stmt = pg_insert(Document).values(values)
    else:
        stmt = sqlite_insert(Document).values(values)
    return stmt.on_conflict_do_nothing(index_elements=["id"])


async def count_documents() -> int:
    async with async_session() as session:
        result = await session.execute(select(func.count()).select_from(Document))
        return int(result.scalar_one())


async def load_to_postgres(rows: list[dict]) -> None:
    async with async_session() as session:
        for start in range(0, len(rows), batch_size):
            batch = rows[start:start + batch_size]
            await session.execute(_insert_stmt(batch))
        await session.commit()


async def load_to_elastic(rows: list[dict]) -> None:
    actions = (
        {
            "_index": settings.elastic_index,
            "_id": row["id"],
            "_source": {"text": row["text"]},
        }
        for row in rows
    )
    await async_bulk(es, actions)


async def load_csv(path: str) -> int:
    rows = read_rows(path)
    await load_to_postgres(rows)
    await load_to_elastic(rows)
    return len(rows)


async def main(path: str) -> None:
    await init_models()
    await init_index()

    count = await load_csv(path)
    print(f"Загружено строк: {count} (Postgres + Elastic)")

    await es.close()
    await engine.dispose()


if __name__ == "__main__":
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "posts.csv"
    asyncio.run(main(csv_path))
