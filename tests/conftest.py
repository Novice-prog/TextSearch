import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.db.database import get_session


async def _override_get_session():
    yield None

@pytest_asyncio.fixture
async def client():
    app.dependency_overrides[get_session] = _override_get_session
    transport = ASGITransport(app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
