import sys

from app.core.config import settings
from app.core.errors import AppError
from app.core.log import setup_logging
from app.providers.llm import LLMProvider
from app.services.clinic import ClinicService

EXIT_WORDS = {"exit", "quit"}


def handle_line(service: ClinicService, text: str) -> str | None:
    """Logic only: takes the text, returns the reply (or None if the text is empty)."""
    text = text.strip()
    if not text:
        return None
    try:
        return service.answer(text)
    except AppError as e:
        return f"Sorry: {e}"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    setup_logging()

    if not settings.api_key:  # fail fast, at startup
        sys.exit("GEMINI_API_KEY is missing. Add it to .env")

    clinic_info = settings.clinic_info_path.read_text(encoding="utf-8")
    service = ClinicService(LLMProvider(), clinic_info)

    print(f"{settings.clinic_name} assistant. Type 'exit' to quit.")
    while True:
        try:
            text = input("> ")
        except (EOFError, KeyboardInterrupt):
            break
        if text.strip().lower() in EXIT_WORDS:
            break
        reply = handle_line(service, text)
        if reply:
            print(reply)


if __name__ == "__main__":
    main()