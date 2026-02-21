# NoChatbot Data Analyze Helper

**[English](./README.md) | [中文](./README_CN.md)**

> Upload any dataset. AI analyzes it and builds an interactive dashboard in real time. No chatbot. No conversation. Just results.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![json-render](https://img.shields.io/badge/json--render-0.8-000000?logo=vercel&logoColor=white)](https://json-render.vercel.app/)
[![Recharts](https://img.shields.io/badge/Recharts-3.7-FF6384)](https://recharts.org/)

## Demo

https://github.com/user-attachments/assets/20260221-0933-02.3536006.mp4

<video src="resource/20260221-0933-02.3536006.mp4" controls width="100%"></video>

## What It Does

Most data analysis tools require you to describe what you want in a chat interface, then wait for the AI to respond. This project takes a different approach:

1. **Upload** a file (CSV, Excel, JSON, or TSV)
2. **AI automatically** detects column types, calculates statistics, finds correlations, and recommends visualizations
3. **A unique dashboard** is generated on the fly — every analysis produces a different UI tailored to your data

No prompting. No back-and-forth. One upload, one dashboard.

## Features

- **Zero-conversation workflow** — drag & drop a file and get a full dashboard instantly
- **Smart data detection** — automatically identifies time-series, categories, percentages, and correlations
- **Dynamic UI generation** — AI generates a unique layout for each dataset using [json-render](https://json-render.vercel.app/)
- **Rich visualizations** — line charts, bar charts, pie charts, progress bars, KPI cards with sparklines
- **AI-powered insights** — each chart includes a one-sentence summary highlighting the key takeaway
- **Multi-format support** — CSV, TSV, JSON, XLSX/XLS
- **Bilingual** — handles both English and Chinese data natively
- **Graceful fallback** — if the LLM is unavailable, a template engine generates the dashboard instead

## Architecture

```
┌──────────────┐     POST /analyze     ┌──────────────────────────┐
│   Frontend   │ ──────────────────▶   │        Backend           │
│  React 19    │                       │                          │
│  + Vite      │     JSON spec         │  analyzer.py  → stats    │
│  + Recharts  │ ◀──────────────────   │  llm.py       → AI spec │
│  + json-render                       │  spec_generator.py       │
└──────────────┘                       │       (template fallback)│
                                       └──────────────────────────┘
```

**Data flow:** File upload → `analyzer.py` parses & computes statistics → `llm.py` sends analysis to LLM which generates a UI spec (with chart summaries) → Frontend renders the spec as an interactive dashboard.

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
LLM_MODEL=claude-opus-4-6-thinking  # optional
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

Open `http://localhost:5173`, upload a file from `sample_data/`, and watch the dashboard appear.

## Sample Data

The `sample_data/` directory contains 60+ datasets across multiple domains:

| Domain | Examples |
|--------|----------|
| Sales & Revenue | sales_data.csv, quarterly_revenue.xlsx |
| IoT & Sensors | iot_sensor_data.csv, smart_home.json |
| E-commerce | e_commerce_orders.csv |
| Finance | stock_prices.csv |
| Education | 教育分析数据.csv |
| Real Estate | 房产分析数据.csv |

## Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Backend | [Python](https://www.python.org/) + [FastAPI](https://fastapi.tiangolo.com/) | API server & data analysis |
| Data | [Pandas](https://pandas.pydata.org/) | Parsing, statistics, correlation |
| AI | OpenAI-compatible API | UI spec generation with chart summaries |
| Frontend | [React 19](https://react.dev/) + [TypeScript](https://www.typescriptlang.org/) | UI rendering |
| UI Engine | [json-render](https://json-render.vercel.app/) | Dynamic component rendering from JSON specs |
| Charts | [Recharts](https://recharts.org/) | Line, bar, pie charts & sparklines |
| Validation | [Zod](https://zod.dev/) | Component prop schema validation |

## License

MIT
