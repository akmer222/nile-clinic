from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]  # the project root


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore")

    clinic_name: str = "Nile Family Clinic"

    # No default: if GEMINI_API_KEY is missing, the app refuses to start.
    gemini_api_key: SecretStr
    llm_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    llm_model: str = "gemini-3.1-flash-lite"
    llm_timeout_seconds: float = 20.0
    llm_max_retries: int = 3

    clinic_info_path: Path = BASE_DIR / "clinic_info.md"

    # Session 4: documents
    upload_dir: Path = BASE_DIR / "data" / "uploads"
    max_upload_bytes: int = 5 * 1024 * 1024  # 5 MB
    chunk_size: int = 800
    chunk_overlap: int = 120

    # Session 6: PostgreSQL and safe booking
    database_url: str = "postgresql+psycopg://clinic:clinic@localhost:5432/clinic"
    use_row_lock: bool = True  # leave True; False is only for the "what if there is no lock?" experiment
    seed_days: int = 14  # how many days ahead slots are created


settings = Settings()
