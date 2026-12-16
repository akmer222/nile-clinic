import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]  # the project root
load_dotenv(BASE_DIR / ".env")


@dataclass(frozen=True)
class Settings:
    clinic_name: str = os.getenv("CLINIC_NAME", "Nile Family Clinic")
    api_key: str = os.getenv("GEMINI_API_KEY", "")
    base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai/"
    model: str = os.getenv("LLM_MODEL", "gemini-3.1-flash-lite")
    timeout_seconds: float = 20.0
    max_retries: int = 3
    clinic_info_path: Path = BASE_DIR / "clinic_info.md"


settings = Settings()