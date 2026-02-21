# Repository Guidelines

## Project Structure & Module Organization
This repository has a split architecture:
- `backend/`: FastAPI service for file ingestion, analysis, and UI-spec generation (`main.py`, `analyzer.py`, `spec_generator.py`, `llm.py`).
- `frontend/`: React + TypeScript (Vite) app that uploads data and renders dynamic components from backend specs (`src/components/*`).
- `sample_data/`: Example datasets (`.csv`, `.json`, `.xlsx`, `.tsv`) for manual validation.

Keep backend logic modular (parse/analyze/spec/LLM separated) and register new UI elements in `frontend/src/components/registry.ts`.

## Build, Test, and Development Commands
Backend (from `backend/`):
- `python -m venv .venv && .venv\\Scripts\\activate`: create and activate virtual environment (Windows).
- `pip install -r requirements.txt`: install backend dependencies.
- `uvicorn main:app --reload --port 8000`: run API locally at `http://localhost:8000`.

Frontend (from `frontend/`):
- `npm install`: install packages.
- `npm run dev`: run Vite dev server.
- `npm run build`: type-check (`tsc -b`) and build production bundle.
- `npm run lint`: run ESLint.
- `npm run preview`: preview built app.

## Coding Style & Naming Conventions
- Python: PEP 8, 4-space indentation, `snake_case` for functions/variables, constants in `UPPER_SNAKE_CASE`.
- TypeScript/React: follow ESLint + TypeScript strict mode; components use `PascalCase` filenames (for example `LineChartComp.tsx`), helpers use `camelCase`.
- Keep props/data contracts explicit and JSON-safe between frontend and backend.

## Testing Guidelines
No first-party automated tests are present yet. Minimum contributor checks:
- Run `npm run lint` and `npm run build` in `frontend/`.
- Manually verify upload + render flow using files in `sample_data/`.
- For backend changes, call `POST /analyze` with at least one tabular and one JSON dataset.

When adding tests, prefer:
- Frontend: Vitest + React Testing Library under `frontend/src/**/*.test.tsx`.
- Backend: `pytest` under `backend/tests/test_*.py`.

## Commit & Pull Request Guidelines
Current history uses short, version-tagged subjects (for example `version 1.0.4 supportAllKindOfData`). Keep commits concise and focused, one logical change per commit.

PRs should include:
- What changed and why.
- Impacted areas (`backend`, `frontend`, or both).
- Before/after screenshots for UI changes.
- Any env/config updates and manual verification steps.

## Security & Configuration Tips
- LLM settings are loaded from environment variables (`LLM_API_KEY`, `LLM_BASE_URL`, optional `LLM_MODEL`).
- Never commit API keys or `.env` files.
- Avoid widening CORS or upload handling without documenting risk and rationale.
