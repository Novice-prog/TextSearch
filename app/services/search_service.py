from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.models import Document
from app.services import elastic, repository

async def get_documents(session: AsyncSession, query: str) -> list[Document]:
    ids = await elastic.search_ids(query, size=settings.search_size)
    documents = await repository.get_documents_by_ids(session, ids)
    return documents

async def delete(session: AsyncSession, doc_id: str) -> bool:
    deleted = await repository.delete_document(session, doc_id)
    await elastic.delete_document(doc_id)
    return deleted