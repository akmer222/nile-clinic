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

### 1.3 Requirements

- Every answer must have a source we can point to.
- Arabic and English both work.

### 1.4 Core flow

One message in -> service builds the prompt -> provider calls the LLM -> one answer out.

### 1.5 Limits

- Can't diagnose or give treatment advice.
- Can't book without the patient confirming.
- Arabic and English only.

## 6. Layers

### AD-1: Code shape (ACCEPTED)

- Decision: layers (API -> Services -> Providers / Repositories, with Core and Prompts shared, and main.py wiring everything).
- Rejected: one big file (grows fast, every smell gets bigger); a big framework (hides the ideas).
- Why layers: every smell has one owner, and every layer can be tested alone.
- Rules: calls flow one way. Services never import FastAPI.
- Cost: more files, but everything has one place.
