import logging

from openai import APIError, OpenAI

from app.core.config import settings
from app.core.errors import LLMError

logger = logging.getLogger(__name__)


class LLMProvider:
    def __init__(self) -> None:
        self._client = OpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=settings.timeout_seconds,
            max_retries=settings.max_retries,  # the SDK retries 429/5xx and connection errors
        )

    def complete(self, messages: list[dict]) -> str:
        try:
            response = self._client.chat.completions.create(
                model=settings.model, messages=messages
            )
        except APIError as e:
            logger.error("LLM call failed: %s", e, exc_info=True)  # technical detail goes to the log
            raise LLMError("The assistant is unavailable right now. Please try again in a minute.") from e

        text = response.choices[0].message.content
        if not text:
            logger.error("LLM returned an empty answer")
            raise LLMError("The assistant could not answer. Please rephrase your question.")
        return text