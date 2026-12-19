class AppError(Exception):
    """Base class for errors we want to show to the user."""

    code = "app_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class LLMError(AppError):
    code = "llm_unavailable"


class NotFoundError(AppError):
    code = "not_found"


class ConflictError(AppError):
    code = "conflict"

class FileTooLargeError(AppError):
    code = "file_too_large"


class UnsupportedFileError(AppError):
    code = "unsupported_file"


class UnreadableFileError(AppError):
    code = "unreadable_file"