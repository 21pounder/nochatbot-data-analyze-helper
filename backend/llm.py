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
- Section: props: {title: string}, 可包含 children
- MetricGroup: 无props, 包含多个 Metric children
- Metric: props: {label: string, value: string, trend?: string}
- AlertCard: props: {level: "warning"|"success", findings: string[]}
- BarChart: props: {labels: string[], datasets: [{name: string, data: number[]}]}
- DataTable: props: {labels: string[], revenue: number[], net_income: number[]}

输出格式：
{
  "root": "root元素的id",
  "elements": {
    "元素id": {
      "type": "组件名",
      "props": {...},
      "children": ["子元素id", ...]  // 可选
    }
  }
}

规则：
1. 只使用上述Catalog中的组件
2. 根据数据特征智能选择展示哪些组件、如何排列
3. 只输出JSON，不要其他文字"""


def generate_spec_with_llm(analysis: dict) -> dict:
    resp = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "claude-opus-4-6-thinking"),
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"以下是数据分析结果，请生成最合适的UI spec：\n{json.dumps(analysis, ensure_ascii=False)}"},
        ],
        max_tokens=4096,
    )
    text = resp.choices[0].message.content
    # 提取JSON（处理可能的markdown包裹）
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())
