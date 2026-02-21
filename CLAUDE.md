# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI-powered data analysis platform: upload a dataset (CSV, Excel, JSON, TSV) → automatic analysis → dynamic interactive dashboard. No chatbot interaction required.

## Commands

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev       # Dev server at localhost:5173
npm run build     # tsc -b && vite build
npm run lint      # ESLint
```

### Manual Testing
Upload files from `sample_data/` through the frontend UI, or POST to `/analyze?mode=ai|template`.

## Architecture

**Data flow:** File upload → `POST /analyze` → analyzer.py parses & analyzes → llm.py generates UI spec (falls back to spec_generator.py templates) → frontend Renderer renders dynamic dashboard.

### Backend (FastAPI, Python)
- `main.py` — Single endpoint `POST /analyze`, CORS open, mode param switches AI vs template
- `analyzer.py` — `read_file()` parses all formats, `analyze()` returns stats, correlations, chart recommendations
- `llm.py` — `generate_spec_with_llm()` calls OpenAI-compatible API (configured via `.env`: `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL`)
- `spec_generator.py` — `generate_spec()` template-based fallback when LLM fails

### Frontend (React 19 + TypeScript + Vite)
- `App.tsx` — Upload UI + loading states + renders dashboard via `Renderer`
- `components/Renderer.tsx` — Custom recursive spec renderer with staggered animation (350ms intervals)
- `components/registry.tsx` — Maps spec component types to React implementations
- `lib/catalog.ts` — json-render component catalog with Zod schemas defining: Section, Row, Column, MetricGroup, Metric, StatCard, BarChart, LineChart, PieChart, DataTable, KPICompare, ProgressBar, AlertCard
- Chart components (`BarChartComp`, `LineChartComp`, `PieChartComp`) wrap Recharts

### Key Dependency
The UI spec system uses `@json-render/core` and `@json-render/react` (Vercel Labs). Documentation is in `json-render-docs.md`.

## Coding Conventions

- Backend uses no automated tests; verify by running lint/build and testing with sample data
- The LLM system prompt (in `llm.py`) constrains output to only use components defined in the catalog
- UI is bilingual (English & Chinese)
