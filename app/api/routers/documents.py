from fastapi import APIRouter, Depends, UploadFile
from fastapi.concurrency import run_in_threadpool

from app.api.deps import get_document_service
from app.api.schemas import DocumentOut
from app.core.config import settings
from app.services.documents import DocumentService

router = APIRouter(tags=["documents"])


@router.post("/documents", response_model=DocumentOut, status_code=201)
async def upload_document(file: UploadFile, service: DocumentService = Depends(get_document_service)):
    # Read at most limit+1 bytes: enough to know it's too big without loading a huge file.
    # file.content_type is never used: it's just another claim.
    data = await file.read(settings.max_upload_bytes + 1)
    result = await run_in_threadpool(service.ingest, file.filename or "", data)
    return DocumentOut.model_validate(result)