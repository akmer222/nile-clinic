import os
import sys
import time
from dotenv import load_dotenv
from openai import OpenAI

# Makes Arabic print correctly in the Windows terminal
sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()
client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
MODEL = "gemini-3.1-flash-lite"

DOC = open("clinic_info.md", encoding="utf-8").read()

SYSTEM = (
    "You are the assistant of a clinic. Answer ONLY from the clinic info below. "
    "If the answer is not in it, reply exactly: مش عارف\n\n{docs}"
)

QUESTIONS = {
    "arabic":  "الدكتور عادل فاضي الخميس امتى؟",
    "price":   "كشف الباطنة بكام؟",
    "missing": "هل بتعملوا أشعة رنين مغناطيسي MRI؟",
}


def ask(question, copies=1):
    docs = "\n\n".join([DOC] * copies)
    start = time.time()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM.format(docs=docs)},
            {"role": "user", "content": question},
        ],
    )
    return (
        response.choices[0].message.content,
        response.usage.prompt_tokens,
        response.usage.completion_tokens,
        round(time.time() - start, 2),
    )


print("=== Task 1: 3 questions, document sent once ===")
for name, q in QUESTIONS.items():
    answer, tokens_in, tokens_out, secs = ask(q)
    print(f"[{name}] in={tokens_in} out={tokens_out} time={secs}s")
    print(f"  {answer}\n")

print("=== Task 2: attempt 3 with 200 vs 1000 copies ===")
for n in (200, 1000):
    try:
        _, tokens_in, _, secs = ask(QUESTIONS["price"], copies=n)
        print(f"x{n}: in={tokens_in} tokens, time={secs}s")
    except Exception as e:
        print(f"x{n}: FAILED -> {type(e).__name__}: {e}")