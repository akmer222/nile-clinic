import structlog
from openai import APIError, OpenAI

from app.core.config import settings
from app.core.errors import LLMError

log = structlog.get_logger(__name__)


class LLMProvider:
    def __init__(self) -> None:
        self._client = OpenAI(
            api_key=settings.gemini_api_key.get_secret_value(),
            base_url=settings.llm_base_url,
            timeout=settings.llm_timeout_seconds,
            max_retries=settings.llm_max_retries,
        )

    def complete(self, messages: list[dict]) -> str:
        try:
            response = self._client.chat.completions.create(model=settings.llm_model, messages=messages)
        except APIError as e:
            log.error("llm_call_failed", error=str(e), exc_info=True)
            raise LLMError("The assistant is unavailable right now. Please try again in a minute.") from e

        text = response.choices[0].message.content
        if not text:
            log.error("llm_empty_answer")
            raise LLMError("The assistant could not answer. Please rephrase your question.")
        return text