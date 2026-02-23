# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev    # Vite dev server on :5173
npm run build  # Production build
```

**Environment variables (backend/.env):**
`LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`, `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `REC_CACHE_TTL`

## Architecture

AI-powered data analysis platform: upload a file or query a database → auto-generate an interactive dashboard (no chat).

**Data flow:** File/DB query → `analyzer.py` (parse, stats, chart recommendations) → `llm.py` (generate json-render spec) → fallback to `spec_generator.py` if LLM fails → frontend renders spec via `Renderer.tsx`.

**Backend endpoints:**
- `POST /analyze` — file upload → spec
- `POST /db/scan` — scan MySQL schema
- `GET /db/recommend` — cached recommended queries (TTL via `REC_CACHE_TTL`, default 1h)
- `POST /db/query` — natural language → SQL → spec
- `POST /db/query-sql` — raw SQL → spec
- `POST /analyze/deep` — e2b sandbox deep analysis

## Key Patterns

**Component system (three layers):**
1. `frontend/src/lib/catalog.ts` — Zod schemas defining all component types and props
2. `frontend/src/components/registry.tsx` — maps type strings to React components via `@json-render/react`
3. `frontend/src/components/Renderer.tsx` — recursive renderer that walks the spec tree with staggered animation

**Spec format:** `{ root: "id", elements: { "id": { type, props, children? } } }`. The LLM must only use component types defined in the catalog.

**LLM fallback:** `main.py` always tries `generate_spec_with_llm()` first, catches any exception, falls back to `generate_spec()` (template-based, deterministic).

**NL2SQL pipeline:** `nl2sql.py` sends schema context + question to LLM → extracts SQL from response (handles markdown wrapping) → `db.py` validates it's SELECT-only via regex + keyword checks.

## Important Conventions

- Every chart component MUST include a `summary` prop (2-4 sentences with specific numbers/patterns).
- LLM output language must match the data's language (Chinese data → Chinese labels).
- `analyzer.py` truncates to last 30 rows (`MAX_ROWS=30`) for display; `db.py` limits queries to 5000 rows.
- SQL safety: `_check_identifier()` whitelist validates table/column names; `FORBIDDEN_SQL_PATTERN` blocks destructive statements.
- Recommendation cache warms on server startup (`@app.on_event("startup")`).
- The LLM system prompt in `llm.py` strictly constrains which chart types can be used based on analyzer recommendations — don't add unrecommended charts.
