from elasticsearch import AsyncElasticsearch

from app.config import settings

es = AsyncElasticsearch(
    settings.elastic_url,
    request_timeout=60,
    retry_on_timeout=True,
    max_retries=5,
)

async def init_index() -> None:
    exists = await es.indices.exists(index=settings.elastic_index)
    if not exists:
        await es.indices.create(
            index=settings.elastic_index,
            mappings={
                "properties": {
                    "text": {"type": "text"},
                }
            },
        )

async def search_ids(query: str, size: int) -> list[str]:
    response = await es.search(
        index=settings.elastic_index,
        query={"match": {"text": query}},
        size=size,
        _source=False,
    )
    return [hit["_id"] for hit in response["hits"]["hits"]]

async def delete_document(doc_id: str) -> None:
    await es.options(ignore_status=404).delete(
        index=settings.elastic_index,
        id=doc_id,
    )