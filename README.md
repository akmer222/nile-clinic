# Nile Family Clinic Assistant

An AI assistant for a family clinic: it answers patient questions from the clinic's own documents
and books appointments safely (no double booking, safe retries, all-or-nothing moves).
Built step by step; `docs/RFC.md` is the design.

## Run
1. Install uv (https://docs.astral.sh/uv/) and Docker Desktop (https://www.docker.com/products/docker-desktop/).
2. `uv sync`
3. Copy `.env.example` to `.env` and put your free Gemini API key in it.
4. `docker compose up -d` (starts PostgreSQL; the data lives in a Docker volume)
5. `uv run fastapi dev`
6. Open http://127.0.0.1:8000/docs

No Docker? Install PostgreSQL normally, create a user `clinic` (password `clinic`) and a database `clinic`,
or set `DATABASE_URL` in `.env` to your own database.

## Check every promise the API makes
`uv run python labs/check_all.py` (needs the database running; it empties the appointments table first)

## Other labs
`uv run python break_it.py` (the database refuses bad data by itself)

## Design
See `docs/RFC.md`: requirements, layers (AD-1), API contract, document ingestion, storage (AD-2), data model.
