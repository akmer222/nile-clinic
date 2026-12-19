# Session 6 Assignment: reliable pipelines and safe booking

## What was built
- `compose.yaml`: PostgreSQL in Docker, data kept in a volume.
- `app/db/`: models (the database guards its own rules), one session per request, seed data (doctors and 30-minute slots).
- `app/repositories/`: all SQL lives here. `app/services/booking.py`: all booking rules live here.
- `labs/check_all.py`: 20 promises checked with one command.

## Task 1: the Checkpoint (run check_all, find the broken promise, find why)
The course's lab came with one broken promise. I rebuilt check_all for this project, and it passes 20/20.
To practise the same skill I broke one safeguard at a time and read what check_all said:

| What I broke | check_all result | Promise that failed | Why |
|---|---|---|---|
| Nothing | 20/20 | none | |
| Removed the row lock, kept the "database rejection -> 409" mapping | 19/20 | 5 identical retries at the same moment: `{409: 4, 201: 1}` | Without the lock all five pass the "have I seen this key?" check at the same time. Only one INSERT wins; the other four hit the UNIQUE rule and become 409 instead of getting the same booking back. |
| Removed the lock AND the 409 mapping | 19/20 | same promise: `{500: 4, 201: 1}` | The database error is not translated, so the caller sees a 500 "Something went wrong". |
| rush-move without one transaction (each move commits alone) | 19/20 | rush-move is all or nothing: `unchanged=False` | The first two moves were already saved when the third failed. |
| Removed the Idempotency-Key lookup | 18/20 | retry with the same key, and 5 identical retries | The retry looks like a new booking of a taken slot, so it gets 409 instead of the original booking. |

How to find a broken promise: run check_all, read the FAIL line (it prints what it got), then ask
"which of the 4 protections guards this?" (saved means saved, the lock, the key, the transaction).

## Task 2: reschedule twice to the same slot. Why is the second one safe without a key?
A reschedule says WHICH appointment and WHERE it should end up. It describes the end state, it doesn't add anything.
The second request finds the appointment already in that slot and changes nothing (see `_move` in booking.py),
so the result is identical: same appointment, same slot, status 200. A booking is different: it CREATES a row,
so repeating it creates a second one, and that's why booking needs an Idempotency-Key.
(check_all promise 16 proves it: both answers are 200 and identical.)

## Task 3: rush_move
Implemented as `POST /appointments/rush-move` -> `BookingService.rush_move`.
One transaction for the whole batch: if any move fails (slot taken, doctor not available, unknown appointment),
NOTHING moves. Moves run in the order given, so a move may use a slot that an earlier move just freed.
(check_all promises 18 and 19.)
Note: I did not have the course's rush_move skeleton, so this is my own version of the idea.

## Task 4: remove the lock, and turn the database's rejection into 409
- Still working: no double booking, ever. `UNIQUE(slot_id)` in the table refuses the second booking, and the
  IntegrityError is turned into 409, so 20 patients on one slot still gave exactly 1 x 201 and 19 x 409 in my runs.
  The database guards its own rules.
- Broken: requests that must be ANSWERED the same way. 5 identical retries at once should all get the same booking
  (201); without the lock 4 of them got 409 (and 500 if the IntegrityError isn't mapped).
- Also lost: losers fail late (at INSERT) instead of early, every loser does the work first, and any rule that a
  UNIQUE constraint can't express (for example "at most N bookings per doctor per day") has no protection at all.
- Conclusion: UNIQUE is the safety net, the lock is what makes the behaviour correct and polite. Keep both.
  To repeat the experiment: set `USE_ROW_LOCK=false` in `.env` and run `uv run python labs/check_all.py`.
  (Timing can differ a little on your machine.)
