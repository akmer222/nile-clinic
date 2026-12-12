# Session 1 Assignment

Model: gemini-3.1-flash-lite (via the OpenAI-compatible endpoint)

## Task 1: three questions, document sent once

| Question                       | Answer       | Tokens in/out | Correct?                |
| ------------------------------ | ------------ | ------------- | ----------------------- |
| Arabic (Dr. Adel on Thursday)  | 5 PM to 9 PM | 167 / 19      | Yes                     |
| Price (internal medicine)      | 450 EGP      | 165 / 11      | Yes                     |
| Missing (MRI, not in the file) | مش عارف      | 170 / 2       | Yes, no invented answer |

## Task 2: attempt 3 with the document x200 vs x1000

- x200: 25,040 input tokens, 1.23s
- x1000: 125,040 input tokens, 3.57s
- No error. Gemini's context window is about 1M tokens, so 125k still fits.
  A model with a smaller window would fail at x1000 with a context-length error.
- Tokens grew 5x and time about 3x.

## Task 3: why is attempt 3 bad even when it works?

1. Cost: I pay for every input token on every question, so sending
   everything each time multiplies the bill (the $203 vs $1.76 gap).
2. Speed and limits: more tokens means slower answers, and one day the
   documents won't fit in the context window.
3. Quality: the relevant paragraph is buried in irrelevant text, so the
   model can miss it. Solution: send only the relevant pieces (RAG).

## Task 4: a real question the file can't answer

"<Do you accept my insurance company?>"
