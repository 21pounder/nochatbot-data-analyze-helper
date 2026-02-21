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
- BarChart: props: {labels: string[], datasets: [{name: string, data: number[]}], title?: string, summary?: string}
- LineChart: props: {labels: string[], datasets: [{name: string, data: number[]}], title?: string, summary?: string}
- PieChart: props: {data: [{name: string, value: number}], title?: string, summary?: string}

Data:
- DataTable: props: {columns: string[], rows: (string|number)[][]}
- KPICompare: props: {items: [{label: string, current: string, previous: string, change: number}]}
- ProgressBar: props: {label: string, value: number, max?: number, color?: string, summary?: string}

Alerts:
- AlertCard: props: {level: "warning"|"success", findings: string[]}

Output format:
{"root": "id", "elements": {"id": {"type": "Component", "props": {...}, "children": ["child-id"]}}}

Rules:
1. Only use components from the catalog above
2. CRITICAL: The input contains a "recommendations" array. Each recommendation tells you WHICH chart type fits this data and WHY. Follow these recommendations. Do NOT add charts that aren't recommended (e.g. don't add a PieChart unless recommended).
3. Charts should each take full width, stacked vertically. Only use Row + Column for small metric cards.
4. If trend arrays exist in summary, use StatCard with sparkline instead of Metric
5. Use ProgressBar only when recommended (percentage/ratio data)
6. Use PieChart ONLY when recommended (few categories with part-to-whole relationship). NEVER use PieChart for frequency counts of many categories.
7. Output labels and titles in the SAME LANGUAGE as the data content.
8. Every chart component (BarChart, LineChart, PieChart, ProgressBar) MUST include a "summary" string prop: 2-4 sentences describing the key insights, notable patterns, outliers, and trends from that chart. Include specific numbers and comparisons where possible. Use the SAME LANGUAGE as the data.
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
