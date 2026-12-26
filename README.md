# NoChatbot Data Analyze Helper

**English** · [中文](./README_CN.md)

Upload tables and documents together. Ask a question or leave it blank for an overview. Follow a finding back to its source, inspect intermediate calculations, and explore the charts. You can also query MySQL using natural language or SQL.

![Agent report with evidence links](./resource/agent-analysis-report.png)

## Try a report

After [starting both services](#quick-start), open [localhost:5173](http://localhost:5173), choose **文件分析** (file analysis), select **选择文件** and upload [sales_data.csv](./sample_data/sales_data.csv). Enter the following question and click **生成报告** (generate report).

> Rank the top three months by Sales in descending order. Include Profit for each month, show a bar chart, and explain how you ranked them.

Under **Agent 分析过程**, inspect the tool calls. Follow a result link such as `A1` to see its input IDs, row count and calculated values. Compare them with `Month`, `Sales` and `Profit` in the CSV. The model chooses the steps, and the backend assigns IDs in execution order.

## Quick start

These Windows PowerShell examples use uv, Python 3.14, Node.js 24 and npm. Start each terminal at the repository root.

### Backend

For file analysis, skip the optional MySQL memory package `memu-py` to avoid conflicting Python version constraints. Install the model client and environment loader explicitly.

```powershell
cd backend
uv venv --python 3.14 .venv
.\.venv\Scripts\Activate.ps1
Get-Content requirements.txt | Where-Object { $_ -notmatch '^memu-py' } | uv pip install -r - openai python-dotenv
```

Create `backend/.env` and replace the placeholders with settings for an OpenAI-compatible Chat Completions endpoint that supports tool calling. The backend initializes its clients at import time and requires `LLM_API_KEY`. For the statistics-only example below, you can set the key to `local-demo` and use `mode=template`.

```dotenv
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://example.com/v1
LLM_MODEL=your-tool-calling-model
```

```powershell
python -m uvicorn main:app --reload --port 8000
```

Open the [API docs](http://localhost:8000/docs). Startup attempts to warm the MySQL recommendation cache. A failed warm-up still allows file analysis.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

### Statistics only

Run this command from the repository root. This request skips the Agent and AI synthesis. Look for the original table in `sources` and chart definitions in `spec`. The web UI uses `mode=ai` by default.

```powershell
curl.exe -F "files=@sample_data/sales_data.csv" "http://localhost:8000/analyze/files?mode=template"
```

## How file analysis works

Drop files or select a folder and review the selection. The browser submits one multipart `files` field per selected file and an optional `question` of up to 1,000 characters.

| Input | Coverage |
| --- | --- |
| One request | 1–12 files, up to 32 MiB each and 64 MiB combined |
| CSV, TSV, JSON, XLS, XLSX | Each table has its own profile. The first eight sheets of each workbook are processed. |
| TXT, Markdown, text PDFs | Up to four excerpts per document, each up to 700 characters. PDF extraction covers the first 80 pages. Run OCR on image-only scans first. |

```mermaid
flowchart TD
    upload["Select files or a folder"] --> parse["Parse inputs and assign source IDs S1, S2…"]
    parse -->|No usable sources| invalid["HTTP 422"]
    parse -->|AI mode| agent["Model selects a tool based on the question and evidence"]
    agent -->|Within budget| tools["Inspect, filter, aggregate, join, correlate or run Python"]
    tools -->|Result ID A1, A2… or tool error| agent
    agent -->|Submit report| check["Validate references and build charts"]
    check --> render["Render findings, evidence and charts"]
    parse -->|Template mode| stats["Per-table statistics and document excerpts"]
    stats --> render
```

| Stage | How to follow the data |
| --- | --- |
| [Parsing](./backend/bundle_analysis.py) | `analyze_bundle` calls `inspect_file` and assigns one source ID per usable sheet, table or document. Tools can access full tables. Document excerpts include line or page locations. |
| [Tool execution](./backend/analysis_agent.py) | `analyze_with_agent` allows up to six regular rounds and 12 analysis calls. Tools inspect, filter, group, compute correlations, join tables or run Python in E2B. Joins validate explicit keys and the declared relationship. |
| [Intermediate results](./backend/analysis_agent.py) | A computed table gets an `A` ID for use in later steps. Each result is limited to 250,000 rows and 100 columns. Computed table previews and Agent charts use the first 30 rows, so sort before plotting a ranking. |
| [Report assembly](./backend/analysis_agent.py) | The model submits findings, limitations and chart choices through `finish_analysis`. The backend keeps findings that cite existing IDs and builds charts from computed tables. Check the evidence to verify the interpretation. |
| [Rendering](./frontend/src/components/FileWorkspace.tsx) | `analysis_steps` records tool purposes, outputs and errors. Links in `findings` point to `sources`. The json-render `Renderer` maps `spec` to the [component registry](./frontend/src/components/registry.tsx). |

### What happens when a step fails?

| Failure | Report behavior |
| --- | --- |
| A file fails to parse | The backend records it in `failures` and continues with usable sources. An invalid file count, an oversized batch or zero usable sources returns HTTP 422. |
| An invalid argument or join relationship | The backend records the error in `analysis_steps` and sends it back to the model. The model can revise its arguments within the remaining budget. Once the budget runs out, the model is asked to finish. |
| Model timeout or rate limit | Agent and fallback requests use a 45-second client timeout with zero SDK retries. Completed tables survive an Agent error. When both valid findings and derived tables are absent, the backend tries synthesis over the first 18 sources. A second failure appears in `limitations`. |
| No usable chart specification | The backend builds charts from the individual table profiles. Document-only reports can consist of text and excerpts. Review `limitations` and `failures` for missing coverage. |

For example, a damaged Q4 file can still leave three quarters of usable charts. Check coverage before treating a subtotal as annual revenue. Each submission runs within one HTTP request. Submitting it again repeats the work, and a server restart requires a fresh upload.

## Data sharing and optional services

AI mode sends the question, schema details, document excerpts and tool observations such as sample rows to the model provider.

- **E2B** Set `E2B_API_KEY` in `backend/.env` for `run_python` and deep analysis. The file Agent uploads selected input tables to a remote sandbox with internet access disabled and a 25-second timeout per code execution.
- **MySQL** Configure `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD` and `DB_NAME` in `backend/.env`. Recommended questions are cached in memory for `REC_CACHE_TTL` seconds (default 3,600). File analysis runs independently of MySQL.
- **memU** An explicit database scan attempts to memorize the schema via the optional `memu-py` package. [Recommendations and SQL generation](./backend/nl2sql.py) read schema metadata via `get_meta()`. File analysis reuses sources and computed tables within the current request.

## API

| Method and path | Purpose |
| --- | --- |
| `POST /analyze/files` | File workspace. Submit repeated multipart `files` fields and an optional `question`. The query parameter `mode` defaults to `ai`. Returns sources, steps, findings, limitations, failures and a chart spec. |
| `POST /analyze` | Upload one table as `file` to receive `analysis` and `spec`. |
| `POST /analyze/deep` | Send `data_csv` and `question` for deep analysis in E2B. |
| `POST /db/scan` · `GET /db/recommend` | Scan MySQL schema or retrieve recommended questions. |
| `POST /db/query` · `POST /db/query-sql` | Submit `question` or `sql`, respectively, to receive SQL, statistics and a dashboard spec. |

## Screenshots

| Home | Recommended queries |
| --- | --- |
| ![Home](./resource/fronted%20%281%29.png) | ![Recommendations](./resource/recommendAnalyze.png) |

| Bar chart | Line chart | Pie chart |
| --- | --- | --- |
| ![Bar](./resource/zhuxing.png) | ![Line](./resource/zhexian.png) | ![Pie](./resource/bingzhuang.png) |

## License

MIT
