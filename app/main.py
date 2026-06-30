import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.config import settings
from app.db.database import init_models
from app.services.elastic import init_index


async def _maybe_load_data() -> None:
    """Load the CSV into DB + index on first startup if the DB is empty."""
    if not settings.auto_load:
        return
    if not os.path.exists(settings.csv_path):
        print(f"[startup] CSV not found at {settings.csv_path!r}, skipping auto-load")
        return

    # Imported lazily to avoid a circular import at module load time.
    from app.scripts.load_data import count_documents, load_csv

    if await count_documents() > 0:
        print("[startup] DB already populated, skipping auto-load")
        return

    print(f"[startup] Loading data from {settings.csv_path!r} ...")
    count = await load_csv(settings.csv_path)
    print(f"[startup] Loaded {count} documents into DB + Elastic")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_models()
    await init_index()
    await _maybe_load_data()
    yield


app = FastAPI(
    title="Document Search Service",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(router)
