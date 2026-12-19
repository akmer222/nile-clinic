# Nile Family Clinic Assistant

An AI assistant for a family clinic: it answers patient questions from the clinic's own documents
and (later) books appointments. Built step by step with docs/RFC.md as the design.

## Run

1. Install uv (https://docs.astral.sh/uv/).
2. `uv sync`
3. Copy `.env.example` to `.env` and put your free Gemini API key in it.
4. `uv run fastapi dev`
5. Open http://127.0.0.1:8000/docs

## Check everything

`uv run python check_api.py` (contract, errors and the upload door)
`uv run python break_it.py` (the database guards its own rules)

## Design

See `docs/RFC.md`: requirements, layers (AD-1), API contract, document ingestion, storage (AD-2) and the data model.
