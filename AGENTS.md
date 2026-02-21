# Repository Guidelines

## Project Structure & Module Organization
- `backend/`: FastAPI service and data-to-spec pipeline (`main.py`, `analyzer.py`, `spec_generator.py`, `llm.py`).
- `frontend/`: React + TypeScript + Vite UI (`src/components`, `src/lib/catalog.ts`, `src/App.tsx`).
- `sample_data/`: local datasets for manual validation (CSV/TSV/JSON/XLSX).
- Root docs: `json-render-docs.md`, `quickstart.md`.

Keep backend logic data-focused (analysis/spec generation) and frontend logic presentation-focused (renderer and components).

## Build, Test, and Development Commands
- Backend setup/run:
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
- Frontend setup/run:
```powershell
cd frontend
npm install
npm run dev
```
- Frontend quality/build:
```powershell
npm run lint     # ESLint on TS/TSX
npm run build    # Type-check + production build
npm run preview  # Preview built app
```

## Coding Style & Naming Conventions
- Python: follow PEP 8, 4-space indentation, `snake_case` for functions/variables, small focused helpers.
- TypeScript/React: 2-space indentation, `PascalCase` for components (`StatCard.tsx`), `camelCase` for functions/props.
- Keep component schemas and registry aligned with `frontend/src/lib/catalog.ts` and `frontend/src/components/registry.tsx`.
- Run `npm run lint` before opening a PR.

## Testing Guidelines
- No automated test suite is currently committed.
- Minimum expectation: manual smoke test with both servers running and at least one file from `sample_data/` uploaded.
- New tests are encouraged:
  - Backend: `backend/tests/test_*.py` with `pytest`.
  - Frontend: `*.test.tsx` near components or under `frontend/src/__tests__/`.

## Commit & Pull Request Guidelines
- Existing history uses short, release-style messages (example: `version 1.0.4 supportAllKindOfData`).
- Prefer concise commits with clear scope, e.g. `frontend: improve chart legend layout`.
- PRs should include:
  - What changed and why.
  - Manual verification steps.
  - Screenshots/GIFs for UI changes.
  - Any config/env updates.

## Security & Configuration Tips
- Configure secrets in `backend/.env` (`LLM_API_KEY`, `LLM_BASE_URL`, optional `LLM_MODEL`).
- Never commit API keys or sensitive datasets.
