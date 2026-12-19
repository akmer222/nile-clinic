import uuid
from dataclasses import dataclass
from pathlib import PurePath

from app.core.config import settings
from app.core.errors import UnreadableFileError
from app.repositories.files import save_upload
from app.services.chunking import chunk_text
from app.services.cleaning import clean_text
from app.services.file_checks import check_upload
from app.services.loaders import load_sections


@dataclass(frozen=True)
class Chunk:
    document_id: str
    section: str
    index: int
    text: str


@dataclass(frozen=True)
class IngestResult:
    document_id: str
    filename: str
    sections: int
    chunks: int


class DocumentService:
    def __init__(self) -> None:
        self._chunks: dict[str, list[Chunk]] = {}  # in memory for now; the database takes over later

    def ingest(self, filename: str, data: bytes) -> IngestResult:
        ext = check_upload(filename, data)  # 1. is it allowed?
        sections = load_sections(data, ext)  # 2. read it (raises if damaged)

        document_id = uuid.uuid4().hex
        chunks: list[Chunk] = []
        for section in sections:
            text = clean_text(section.text)  # 3. clean
            for piece in chunk_text(text, settings.chunk_size, settings.chunk_overlap):  # 4. cut
                chunks.append(Chunk(document_id, section.label, len(chunks), piece))
        if not chunks:
            raise UnreadableFileError("No readable text found in the file (is it a scanned PDF?)")

        save_upload(document_id, data, ext)  # 5. save only a file that passed everything
        self._chunks[document_id] = chunks
        return IngestResult(document_id, PurePath(filename).name, len(sections), len(chunks))