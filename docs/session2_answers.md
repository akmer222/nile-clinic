# Session 2 Assignment

## Task 1: RFC and AD-1

Completed in docs/RFC.md (sections 1.1 to 1.5, and AD-1 with the layers decision).

## Task 2: CLINIC_NAME

- Files changed: 3 (.env, core/config.py, prompts/system.py).
- Smell fixed: #2 (missing settings), and partly #4 (prompt text buried in code).
- Test: changed CLINIC_NAME in .env and the assistant used the new name
  without touching any .py file.

## Task 3: another smell in the main.py loop

- Smell: mixed responsibilities. The loop did input, exit handling, empty-input
  handling, the service call, error translation and printing all in one function.
- Refactoring: extract function (handle_line).
- Result: the loop only does input/output, and handle_line holds the logic.

## Task 4: LLM server down, who logs?

- The provider logs the technical error (it knows the detail) to logs/app.log.
- The outermost layer (main) shows the user a friendly message.
- The service does neither: it lets LLMError pass through.
- Test: set a wrong LLM_MODEL, saw only the friendly message on screen and the
  full error in the log file.
