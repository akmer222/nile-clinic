from dataclasses import dataclass
from io import BytesIO

from pypdf import PdfReader

from app.core.errors import UnreadableFileError


@dataclass(frozen=True)
class Section:
    label: str  # "page 3" or "whole file", kept so an answer can point to its source
    text: str


def load_sections(data: bytes, ext: str) -> list[Section]:
    if ext == ".pdf":
        return _load_pdf(data)
    return [Section("whole file", data.decode("utf-8-sig"))]


def _load_pdf(data: bytes) -> list[Section]:
    try:
        reader = PdfReader(BytesIO(data))
        return [Section(f"page {i}", page.extract_text() or "") for i, page in enumerate(reader.pages, start=1)]
    except Exception as e:  # pypdf raises many error types for damaged files; all mean "unreadable"
        raise UnreadableFileError("The PDF is damaged or unreadable") from e