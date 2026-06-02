# Backend Scaffold

This backend is organized around the PRS assessment workflow:

- `app/api`: FastAPI route handlers
- `app/services`: orchestration between routes and domain logic
- `app/extraction`, `app/parsing`, `app/matching`, `app/assessment`, `app/evidence`, `app/reports`: core pipeline stages
- `app/schemas`: shared request/response and domain models
- `data`: runtime artifacts and standards repositories
- `scripts`: repository-building and maintenance utilities
- `tests`: backend test suites grouped by feature area

Suggested next steps:

1. Create a virtual environment and install dependencies from `requirements.txt`.
2. Implement `app/core/config.py` and `app/main.py` first so the API can boot.
3. Build one vertical slice end-to-end, starting with upload and extraction.
