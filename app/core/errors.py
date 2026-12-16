class AppError(Exception):
    """Base class for errors we want to show to the user."""


class LLMError(AppError):
    """The LLM call failed."""