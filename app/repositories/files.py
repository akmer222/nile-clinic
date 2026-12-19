from app.core.config import settings


def save_upload(document_id: str, data: bytes, ext: str) -> str:
    """The name on disk is our own random id plus an allowlisted extension.
    The uploaded name is never used, so a name like ../../x can't escape the folder."""
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{document_id}{ext}"
    (settings.upload_dir / stored_name).write_bytes(data)
    return stored_name