# claimpilot-legacy: SinistraNet (simulated customer system)

![ci](https://github.com/AndreAnand/claimpilot-legacy/actions/workflows/ci.yml/badge.svg) ![python](https://img.shields.io/badge/python-3.12-blue) ![mcp](https://img.shields.io/badge/MCP-read--only-6f42c1) ![license](https://img.shields.io/badge/license-MIT-green) ![data](https://img.shields.io/badge/data-100%25%20synthetic-orange)

> Part of **[ClaimPilot](https://github.com/AndreAnand/claimpilot-platform)**, a claims-triage copilot built as a Forward Deployed Engineering engagement. Start at the hub for the architecture and the full stack.

Part of **ClaimPilot**, an FDE showcase: a claims-triage copilot built like a real customer engagement (Discover → Connect → Build → Ship → Prove → Hand off). See `claimpilot-platform/docs/PLAN.md`.

This repo is **the customer's world**: the legacy system a Forward Deployed Engineer has to learn and connect to. Everything is synthetic.

## What's inside

| Part | Where | Why it exists |
|---|---|---|
| Legacy claims API (FastAPI, port 8000) | `src/legacy_claims/app.py` | French field names, dd/mm/yyyy dates, no OpenAPI, undocumented fields and endpoints |
| Back-office UI with login | `/backoffice` (user `gestionnaire` / `demo`) | Target for Playwright MCP exploration |
| Partner garage pages | `/partenaires/garages/GAR-001` | Prose pages for extraction exercises (Firecrawl-style) |
| Synthetic data generator | `src/legacy_claims/generator.py` | 2,000 policies, 3,000 claims, 40 garages, fixed seed |
| Data warehouse (Postgres) | `sql/warehouse.sql`, `docs/warehouse.md` | Fraud signals and repair benchmarks, read-only role |
| Customer documents (FR) | `customer-docs/` | Triage procedure (.docx), garage agreement (.pdf), training deck (.pptx) |
| Outdated official API doc | `docs/SinistraNet-API-v1.md` | Realistic gap between doc and reality |
| Planted security tests | `SECURITY_TESTS.md` | Prompt injection in a garage quote, PII field |

## Run

**In the full stack (recommended):** see `claimpilot-platform` → `make up`.

**Standalone (VS Code Dev Container or local Python 3.12):**

```bash
make install
make run            # http://localhost:8000/health, SQLite auto-seeded
curl -H "Authorization: Bearer dev-legacy-token" http://localhost:8000/v1/sinistres/SIN-00000001
```

## Test

```bash
make test   # 10 tests: auth, legacy shape, pagination, back-office login, planted cases
make lint
```

## API (what really exists)

| Endpoint | Documented? |
|---|---|
| `GET /v1/sinistres/{id}` | Yes, but fields are outdated |
| `GET /v1/sinistres?num_police=&statut=&page=&taille=` | No (`X-Total-Count` header) |
| `GET /v1/polices/{id}` | Partly |
| `GET /v1/garages`, `/v1/garages/{id}` | No |
| `GET /v1/sinistres/{id}/pieces`, `/v1/pieces/{id}/{file}` | No |

The undocumented column on purpose: finding these is the job of `claimpilot-discovery`.
