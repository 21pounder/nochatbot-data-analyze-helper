# NoChatbot Data Analyze Helper

**[English](./README.md) | [中文](./README_CN.md)**

> Upload any dataset or connect a database. AI analyzes it and builds an interactive dashboard in real time. No chatbot. No conversation. Just results.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![json-render](https://img.shields.io/badge/json--render-0.8-000000?logo=vercel&logoColor=white)](https://json-render.vercel.app/)
[![Recharts](https://img.shields.io/badge/Recharts-3.7-FF6384)](https://recharts.org/)

## Screenshots

| Frontend | Recommended Queries |
|----------|-------------------|
| ![Frontend](resource/fronted%20(1).png) | ![Recommend](resource/recommendAnalyze.png) |

| Bar Chart | Line Chart | Pie Chart |
|-----------|------------|-----------|
| ![Bar](resource/zhuxing.png) | ![Line](resource/zhexian.png) | ![Pie](resource/bingzhuang.png) |

> The screenshots above show a few examples. The system also generates progress bars, KPI comparison cards, sparkline stat cards, data tables, alert cards, and more — all chosen automatically based on your data.

## What It Does

Most data analysis tools require you to describe what you want in a chat interface. This project takes a different approach:

**Mode 1 — File Upload:**
1. Upload a file (CSV, Excel, JSON, or TSV)
2. AI automatically detects column types, calculates statistics, finds correlations, and recommends visualizations
3. A unique dashboard is generated on the fly

**Mode 2 — Database Query:**
1. Connect to a MySQL database and scan the schema
2. AI generates recommended analytical queries based on your data
3. Ask questions in natural language — they're converted to SQL automatically
4. Or write SQL directly — results are visualized the same way

No prompting. No back-and-forth. One action, one dashboard.

## Features

- **Zero-conversation workflow** — drag & drop a file or ask a question, get a full dashboard
- **Smart data detection** — automatically identifies time-series, categories, percentages, and correlations
- **Dynamic UI generation** — AI generates a unique layout for each dataset using [json-render](https://json-render.vercel.app/)
- **Rich visualizations** — line charts, bar charts, pie charts, progress bars, KPI cards with sparklines
- **AI-powered insights** — each chart includes a summary highlighting key takeaways
- **Database integration** — connect MySQL, scan schema, get AI-recommended queries
- **Natural language queries** — ask questions in plain language, get SQL + visualizations
- **Deep analysis** — optional e2b sandbox for advanced multi-step research
- **Multi-format support** — CSV, TSV, JSON, XLSX/XLS
- **Bilingual** — handles both English and Chinese data natively
- **Graceful fallback** — if the LLM is unavailable, a template engine generates the dashboard instead
- **Recommendation caching** — recommended queries are cached on server startup (configurable TTL)

## Architecture

```
┌──────────────┐                        ┌──────────────────────────────┐
│   Frontend   │  POST /analyze         │          Backend             │
│  React 19    │ ────────────────────▶  │                              │
│  + Vite      │                        │  analyzer.py  → stats        │
│  + Recharts  │  POST /db/query        │  llm.py       → AI spec     │
│  + json-render ────────────────────▶  │  nl2sql.py    → NL to SQL   │
│              │                        │  db.py        → MySQL        │
│              │  JSON spec             │  e2b_runner.py→ deep analysis│
│              │ ◀────────────────────  │  spec_generator.py (fallback)│
└──────────────┘                        └──────────────────────────────┘
```

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
```

Create a `.env` file:

```env
LLM_API_KEY=your-api-key
LLM_BASE_URL=your-base-url
LLM_MODEL=claude-opus-4-6-thinking   # optional

# Database (optional, for DB mode)
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your-password
DB_NAME=your-database

# Cache
REC_CACHE_TTL=3600   # recommendation cache TTL in seconds, default 1h
```

```bash
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/analyze` | Upload file → analysis → dashboard spec |
| POST | `/db/scan` | Scan MySQL database schema |
| GET | `/db/recommend` | Get AI-recommended queries (cached) |
| POST | `/db/query` | Natural language → SQL → dashboard spec |
| POST | `/db/query-sql` | Direct SQL → dashboard spec |
| POST | `/analyze/deep` | Deep analysis via e2b sandbox |

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Backend | [Python](https://www.python.org/) + [FastAPI](https://fastapi.tiangolo.com/) | API server & data analysis |
| Data | [Pandas](https://pandas.pydata.org/) | Parsing, statistics, correlation |
| Database | [PyMySQL](https://pymysql.readthedocs.io/) | MySQL connection & queries |
| AI | OpenAI-compatible API | Spec generation, NL2SQL, recommendations |
| Frontend | [React 19](https://react.dev/) + [TypeScript](https://www.typescriptlang.org/) | UI rendering |
| UI Engine | [json-render](https://json-render.vercel.app/) | Dynamic component rendering from JSON specs |
| Charts | [Recharts](https://recharts.org/) | Line, bar, pie charts & sparklines |
| Validation | [Zod](https://zod.dev/) | Component prop schema validation |

## License

MIT
