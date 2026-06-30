from datetime import datetime
from types import SimpleNamespace

from app.services import elastic, repository


def make_doc(doc_id, text, created_date, rubrics=None):
    return SimpleNamespace(
        id=doc_id,
        text=text,
        rubrics=rubrics or [],
        created_date=created_date,
    )


async def test_search_returns_documents(client, monkeypatch):
    docs = [
        make_doc("2", "второй документ", datetime(2023, 5, 2)),
        make_doc("1", "первый документ", datetime(2023, 5, 1)),
    ]

    async def fake_search_ids(query, size):
        return ["2", "1"]

    async def fake_get_documents_by_ids(session, ids):
        return docs

    monkeypatch.setattr(elastic, "search_ids", fake_search_ids)
    monkeypatch.setattr(repository, "get_documents_by_ids", fake_get_documents_by_ids)

    response = await client.get("/search", params={"q": "документ"})

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["id"] == "2"
    assert data[0]["text"] == "второй документ"
    assert data[0]["rubrics"] == []


async def test_search_requires_query(client):
    response = await client.get("/search")
    assert response.status_code == 422


async def test_search_empty_result(client, monkeypatch):
    async def fake_search_ids(query, size):
        return []

    async def fake_get_documents_by_ids(session, ids):
        return []

    monkeypatch.setattr(elastic, "search_ids", fake_search_ids)
    monkeypatch.setattr(repository, "get_documents_by_ids", fake_get_documents_by_ids)

    response = await client.get("/search", params={"q": "ничегонетакого"})

    assert response.status_code == 200
    assert response.json() == []


async def test_delete_existing_document(client, monkeypatch):
    async def fake_delete_repo(session, doc_id):
        return True

    async def fake_delete_elastic(doc_id):
        return None

    monkeypatch.setattr(repository, "delete_document", fake_delete_repo)
    monkeypatch.setattr(elastic, "delete_document", fake_delete_elastic)

    response = await client.delete("/documents/1")

    assert response.status_code == 204


async def test_delete_missing_document(client, monkeypatch):
    async def fake_delete_repo(session, doc_id):
        return False

    async def fake_delete_elastic(doc_id):
        return None

    monkeypatch.setattr(repository, "delete_document", fake_delete_repo)
    monkeypatch.setattr(elastic, "delete_document", fake_delete_elastic)

    response = await client.delete("/documents/999")

    assert response.status_code == 404