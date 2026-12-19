import sys

from app.core.config import settings
from app.providers.llm import LLMProvider

sys.stdout.reconfigure(encoding="utf-8")
llm = LLMProvider()
info = settings.clinic_info_path.read_text(encoding="utf-8")
question = "الدكتور عادل فاضي الخميس امتى؟ والكشف بكام؟"
booking = "احجزلي موعد الخميس 6 م مع دكتور عادل"


def ask(system, user):
    return llm.complete([{"role": "system", "content": system}, {"role": "user", "content": user}])


print("1 no info    :", ask("You are the assistant of a clinic.", question))
print("2 with info  :", ask(f"Answer ONLY from this info. Otherwise say: مش عارف\n{info}", question))
print("4 booking    :", ask(f"Answer ONLY from this info:\n{info}", booking))