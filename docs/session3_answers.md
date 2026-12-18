# Session 3 Assignment

## Task 1: RFC section 9

Contract added to docs/RFC.md (endpoints, success codes, errors, one error shape).

## Task 2: GET /specialties

- Added list_specialties in DoctorService and the route.
- Layers it did not need: Providers and Prompts (no LLM). Repositories does not exist yet.

## Task 3: max_fee

- /docs shows max_fee as an optional integer with a minimum.
- max_fee=-5 and max_fee=0 return 422 before my code runs, in the one error shape.

## Task 4: phone "0101234"

- My guess: <write your guess>
- Real result before the fix: 201 (accepted).
- The line that decided: `phone: str` in AppointmentRequest.
- Fix: Field(pattern=...) in the schema. Now it returns 422.
