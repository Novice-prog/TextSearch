from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Document

async def get_documents_by_ids(session: AsyncSession, ids: list[str]) -> list[Document]:
    if not ids:
        return []

    stmt = (
        select(Document)
        .where(Document.id.in_(ids))
        .order_by(Document.created_date.desc())
    )

    result = await session.execute(stmt)
    return list(result.scalars().all())

async def delete_document(session: AsyncSession, doc_id: str) -> bool:
    stmt = (
        delete(Document)
        .where(Document.id == doc_id)
    )

    result = await session.execute(stmt)
    await session.commit()
    return result.rowcount > 0