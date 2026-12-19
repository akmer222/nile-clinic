# RFC-001: Nile Family Clinic Assistant

## 1. Overview

### 1.1 The problem

- Who: patients, and the reception staff who answer the phone.
- What hurts: the same questions (doctor days, prices, booking) arrive by phone all day.
- Today: staff answer by hand, and patients wait or give up.
- Why now: an LLM can answer from the clinic's own information.

### 1.2 What we will and won't do

- Do: answer clinic questions from the clinic info; later, book appointments.
- Won't: give medical advice or diagnoses.
- Needs: every answer comes from the clinic info, otherwise "مش عارف".

### 1.3 Requirements (each one has a source)

- R-1 Every answer comes from the clinic information. Source: Session 1, attempt 1.
- R-2 If the information isn't there, the assistant says "مش عارف". Source: Session 1, attempt 2.
- R-3 Send only the parts that answer the question. Source: Session 1, attempt 3 (cost and speed).
- R-4 Booking is done by code, after the patient confirms. Source: Session 1, attempt 4.

### 1.4 Core flow

One message in -> service builds the prompt -> provider calls the LLM -> one answer out.

### 1.5 Limits

- Can't diagnose or give treatment advice.
- Can't book without the patient confirming.
- Arabic and English only.

### 1.6 Constraints (who can be hurt)

- Patients: a wrong price, hour or booking wastes their time and money; medical advice could harm them.
- Clinic: leaked patient phone numbers and wrong answers damage trust.
- Staff: bad bookings mean manual fixing.

## 6. Layers

### AD-1: Code shape (ACCEPTED)

- Decision: layers (API -> Services -> Providers / Repositories, with Core and Prompts shared, and main.py wiring everything).
- Rejected: one big file (grows fast, every smell gets bigger); a big framework (hides the ideas).
- Why layers: every smell has one owner, and every layer can be tested alone.
- Rules: calls flow one way. Services never import FastAPI.
- Cost: more files, but everything has one place.

## 9. API Contract

| Endpoint           | Success | Errors                                                                          |
| ------------------ | ------- | ------------------------------------------------------------------------------- |
| GET /health        | 200     | -                                                                               |
| POST /chat         | 200     | 422 invalid input, 503 LLM unavailable                                          |
| GET /doctors       | 200     | 422                                                                             |
| POST /appointments | 201     | 404 doctor not found, 409 slot taken or doctor not available, 422 invalid input |

Error shape (every error, no exceptions):
{"error": {"code": "not_found", "message": "Doctor 99 not found"}}

## AD-2: Storage (ACCEPTED)

- Options: (a) keep everything in memory, (b) a SQLite file, (c) PostgreSQL in Docker.
- Choice: SQLite while we design and test the schema; PostgreSQL in Docker for the real service.
- Why not memory: bookings vanish when the app restarts (we use the data longer than the program lives).
- What changed our mind: memory lost the bookings on restart, so we moved to a database.
  SQLite lets only one writer at a time, which won't survive two patients booking at once, so the real
  service moves to PostgreSQL. "Works on my laptop" isn't enough, so the app and the database run in Docker.
- Cost: more tools to learn (SQL, a driver, Docker), but the data survives and the rules are enforced.

## 11. Data Model

- doctors(id PK, name NOT NULL, specialty NOT NULL, fee NOT NULL CHECK fee > 0)
- patients(id PK, full_name NOT NULL, phone NOT NULL CHECK 11-digit Egyptian mobile, UNIQUE(phone, full_name))
- slots(id PK, doctor_id FK, starts_at NOT NULL, UNIQUE(doctor_id, starts_at))
- appointments(id PK, patient_id FK, slot_id FK UNIQUE) -- UNIQUE slot_id: one booking per slot
  Rule: the database enforces its own rules. The API is the first guard, never the only one.
