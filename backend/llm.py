import os
import json
import httpx
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    http_client=httpx.Client(trust_env=False),
)

SYSTEM_PROMPT = """You are a data analysis UI generator. Given analysis results from ANY dataset, generate a json-render spec (JSON).

Component Catalog:

Layout:
- Section: props: {title: string}, has children
- Row: props: {gap?: number}, horizontal children
- Column: props: {flex?: number}, inside Row

Metrics:
- MetricGroup: no props, wraps Metric/StatCard children
- Metric: props: {label: string, value: string, trend?: string}
- StatCard: props: {label: string, value: string, trend?: string, sparkline?: number[]}

Charts:
- BarChart: props: {labels: string[], datasets: [{name: string, data: number[]}], title?: string}
- LineChart: props: {labels: string[], datasets: [{name: string, data: number[]}], title?: string}
- PieChart: props: {data: [{name: string, value: number}], title?: string}

Data:
- DataTable: props: {columns: string[], rows: (string|number)[][]}
- KPICompare: props: {items: [{label: string, current: string, previous: string, change: number}]}
- ProgressBar: props: {label: string, value: number, max?: number, color?: string}

Alerts:
- AlertCard: props: {level: "warning"|"success", findings: string[]}

Output format:
{"root": "id", "elements": {"id": {"type": "Component", "props": {...}, "children": ["child-id"]}}}

Rules:
1. Only use components from the catalog above
2. Choose components intelligently based on data characteristics
3. Charts should each take full width, stacked vertically. Only use Row + Column for small metric cards, NOT for charts.
4. Use LineChart for sequential/time-series trends, BarChart ONLY for categorical comparisons, PieChart for proportions/distributions
5. Must use at least 3 different chart/data component types
6. Use ProgressBar for ratio/percentage values (0-100)
7. If trend arrays exist in summary, use StatCard with sparkline instead of Metric
8. IMPORTANT: Output labels and titles in the SAME LANGUAGE as the data content. If data has Chinese headers, use Chinese. If English, use English.
9. Output ONLY valid JSON, no other text"""


def generate_spec_with_llm(analysis: dict) -> dict:
    resp = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "claude-opus-4-6-thinking"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Here is the analysis result. Generate the best UI spec:\n{json.dumps(analysis, ensure_ascii=False)}"},
        ],
        max_tokens=8192,
    )
    text = resp.choices[0].message.content
    # 提取JSON（处理可能的markdown包裹）
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())
