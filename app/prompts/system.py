from app.core.config import settings


def system_prompt(clinic_info: str) -> str:
    return (
        f"You are the assistant of {settings.clinic_name}. "
        "Answer ONLY from the clinic info below. "
        "If the answer is not in it, reply exactly: مش عارف\n\n"
        f"{clinic_info}"
    )