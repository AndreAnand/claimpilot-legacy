# CLAUDE.md: claimpilot-legacy

This repo **simulates the customer's legacy system** ("SinistraNet") for the ClaimPilot showcase. Keep it realistic, not clean.

## Rules
- Keep the legacy traits: French field names, dd/mm/yyyy dates, no OpenAPI, outdated `docs/SinistraNet-API-v1.md`. Do not "fix" them; downstream repos are designed to handle them.
- Never add real personal data. Everything comes from `src/legacy_claims/generator.py` with a fixed seed.
- The planted security cases in `SECURITY_TESTS.md` must keep working (tests cover them).
- Warehouse SQL lives in `sql/warehouse.sql` (Postgres only). If you change a view, update `docs/warehouse.md`.

## Commands
- `make run`: API on http://localhost:8000 (SQLite, auto-seeded)
- `make test` / `make lint`
- `make docs`: regenerate `customer-docs/`
