# Repository Guidelines

## Project Structure & Module Organization
- `backend/`: FastAPI service and analysis pipeline (`main.py`, `analyzer.py`, `llm.py`, `db.py`, `nl2sql.py`).
- `frontend/`: React 19 + TypeScript app (Vite). UI components live in `frontend/src/components/`, JSON catalog/registry in `frontend/src/lib/` and `frontend/src/components/registry.tsx`.
- `sample_data/`: local datasets for smoke testing uploads.
- `resource/`: demo media assets.
- `.github/workflows/pylint.yml`: Python lint CI job.

## Build, Test, and Development Commands
- Backend setup:
  - `cd backend && pip install -r requirements.txt`
  - `uvicorn main:app --reload --port 8000` (runs API at `http://localhost:8000`)
- Frontend setup:
  - `cd frontend && npm install`
  - `npm run dev` (local app at `http://localhost:5173`)
- Frontend quality/build:
  - `npm run lint` (ESLint for `ts/tsx`)
  - `npm run build` (TypeScript compile + Vite production build)
  - `npm run preview` (serve built app)

## Coding Style & Naming Conventions
- Python: 4-space indentation, `snake_case` for functions/variables, small focused functions.
- TypeScript/React: `PascalCase` for components (`StatCard.tsx`), `camelCase` for helpers/hooks.
- Keep component contracts aligned with the JSON render catalog (`BarChart`, `LineChart`, `PieChart`, etc.).
- Run `npm run lint` before opening a PR; keep imports and unused variables clean.

## Testing Guidelines
- There is no committed unit-test suite yet for backend or frontend.
- Minimum check before PR:
  - `npm run lint`
  - `npm run build`
  - Manual smoke test: upload at least one file from `sample_data/` and verify dashboard rendering.
- For backend logic changes, add targeted tests when introducing non-trivial parsing/query behavior.

## Commit & Pull Request Guidelines
- Current history is release-oriented (`version <semver> <note>`, e.g., `version 2.1.0 support personal database analyze`).
- Prefer concise, imperative commit subjects; include scope when useful (e.g., `backend: tighten SQL guard`).
- PRs should include:
  - What changed and why
  - Manual verification steps
  - UI screenshots/GIFs for frontend changes
  - Linked issue/task reference

## Security & Configuration Tips
- Use `backend/.env` for `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`, and DB credentials (`DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`).
- Never commit secrets. Keep generated metadata (`backend/db_meta.json`) out of version control.
