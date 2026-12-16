from app.core.enums import Role
from app.prompts.system import system_prompt
from app.providers.llm import LLMProvider


class ClinicService:
    def __init__(self, provider: LLMProvider, clinic_info: str) -> None:
        self._provider = provider
        self._clinic_info = clinic_info

    def answer(self, question: str) -> str:
        messages = [
            {"role": Role.SYSTEM.value, "content": system_prompt(self._clinic_info)},
            {"role": Role.USER.value, "content": question},
        ]
        return self._provider.complete(messages)  # returns the answer, never prints