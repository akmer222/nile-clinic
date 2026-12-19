from pathlib import PurePath

from app.core.config import settings
from app.core.errors import FileTooLargeError, UnreadableFileError, UnsupportedFileError

ALLOWED = {".pdf", ".md", ".txt"}  # an allowlist: anything not listed is rejected


def check_upload(filename: str, data: bytes) -> str:
    """Returns the extension we trust. Raises if any claim from the stranger is false."""
    ext = PurePath(filename or "").suffix.lower()
    if ext not in ALLOWED:
        raise UnsupportedFileError(f"File type '{ext or 'none'}' is not allowed. Allowed: {', '.join(sorted(ALLOWED))}")
    if not data:
        raise UnreadableFileError("The file is empty")
    if len(data) > settings.max_upload_bytes:
        raise FileTooLargeError(f"The file is larger than {settings.max_upload_bytes // (1024 * 1024)} MB")

    if ext == ".pdf":
        if not data.startswith(b"%PDF-"):  # magic bytes: what the file REALLY is
            raise UnsupportedFileError("The file content is not a PDF")
    else:
        if b"\x00" in data:
            raise UnsupportedFileError("The file content is not text")
        try:
            data.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise UnsupportedFileError("The text file must be UTF-8") from None
    return ext