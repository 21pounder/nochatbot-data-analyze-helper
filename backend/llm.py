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

SYSTEM_PROMPT = """你是一个数据分析UI生成器。根据用户上传的财务数据分析结果，生成一个 json-render spec（JSON格式）。

可用组件（Catalog）：

布局组件：
- Section: props: {title: string}, 可包含 children
- Row: props: {gap?: number}, 包含多个 children 水平排列
- Column: props: {flex?: number}, 放在 Row 内部

指标组件：
- MetricGroup: 无props, 包含多个 Metric/StatCard children
- Metric: props: {label: string, value: string, trend?: string}
- StatCard: props: {label: string, value: string, trend?: string, sparkline?: number[]}（带迷你柱状图的增强指标卡）

图表组件：
- BarChart: props: {labels: string[], datasets: [{name: string, data: number[]}], title?: string}
- LineChart: props: {labels: string[], datasets: [{name: string, data: number[]}], title?: string}
- PieChart: props: {data: [{name: string, value: number}], title?: string}

数据组件：
- DataTable: props: {labels: string[], revenue: number[], net_income: number[]}
- KPICompare: props: {items: [{label: string, current: string, previous: string, change: number}]}
- ProgressBar: props: {label: string, value: number, max?: number, color?: string}

提示组件：
- AlertCard: props: {level: "warning"|"success", findings: string[]}

输出格式：
{
  "root": "root元素的id",
  "elements": {
    "元素id": {
      "type": "组件名",
      "props": {...},
      "children": ["子元素id", ...]
    }
  }
}

规则：
1. 只使用上述Catalog中的组件
2. 根据数据特征智能选择展示哪些组件、如何排列
3. 用 Row + Column 做双栏布局，让仪表盘更丰富
4. 如果有 sparklines 数据，必须用 StatCard（不要用 Metric）
5. 如果有 cost_structure 数据，必须用 PieChart 展示
6. 如果有 kpi_compare 数据，必须用 KPICompare 展示
7. 禁止全部使用 BarChart！趋势数据必须用 LineChart，只有对比数据才用 BarChart
8. 必须同时使用至少3种不同的图表/数据组件（从 LineChart、PieChart、BarChart、KPICompare、ProgressBar、DataTable 中选）
9. 用 ProgressBar 展示比率类指标（如毛利率、负债率）
10. 只输出JSON，不要其他文字"""


def generate_spec_with_llm(analysis: dict) -> dict:
    resp = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "claude-opus-4-6-thinking"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"以下是数据分析结果，请生成最合适的UI spec：\n{json.dumps(analysis, ensure_ascii=False)}"},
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
