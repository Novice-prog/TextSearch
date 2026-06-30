from fastapi import Depends, Query, APIRouter, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_session
from app.api.schemas import DocumentOut
from app.services import search_service

router = APIRouter()

@router.get("/search", response_model=list[DocumentOut])
async def search(
        session: AsyncSession = Depends(get_session),
        q: str = Query(..., min_length=1, description="Текст поискового запроса")):
    documents = await search_service.get_documents(session, q)
    return documents

@router.delete("/documents/{doc_id}", status_code=204)
async def delete_document(
        doc_id: str,
        session: AsyncSession = Depends(get_session),
    ):
    deleted = await search_service.delete(session, doc_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")

