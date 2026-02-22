import os
import json
import httpx
from openai import OpenAI
from dotenv import load_dotenv
from db import get_meta

load_dotenv()

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    http_client=httpx.Client(trust_env=False),
)


def _schema_context():
    meta = get_meta()
    return json.dumps(meta, ensure_ascii=False)


def generate_recommendations() -> list[dict]:
    ctx = _schema_context()
    resp = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "claude-opus-4-6-thinking"),
        messages=[
            {"role": "system", "content": (
                "You are a data analyst. Given a database schema, generate 4-5 recommended analytical queries. "
                "Each query should reveal meaningful business insights.\n"
                "Output JSON array: [{\"title\": \"...\", \"description\": \"...\", \"sql\": \"SELECT ...\"}]\n"
                "Rules:\n"
                "1. Only SELECT statements\n"
                "2. Titles and descriptions in the SAME LANGUAGE as the data/column names\n"
                "3. Queries should cover different analytical angles (trends, distributions, comparisons, rankings)\n"
                "4. Output ONLY valid JSON, no other text"
            )},
            {"role": "user", "content": f"Database schema:\n{ctx}"},
        ],
        max_tokens=2048,
    )
    text = resp.choices[0].message.content
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


def nl_to_sql(question: str) -> str:
    ctx = _schema_context()
    resp = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "claude-opus-4-6-thinking"),
        messages=[
            {"role": "system", "content": (
                "You are a SQL expert. Given a database schema and a natural language question, "
                "generate a single SELECT SQL query that answers the question.\n"
                "Rules:\n"
                "1. Only SELECT statements\n"
                "2. Use proper JOINs based on the foreign key relationships\n"
                "3. Output ONLY the SQL query, no explanation, no markdown"
            )},
            {"role": "user", "content": f"Database schema:\n{ctx}\n\nQuestion: {question}"},
        ],
        max_tokens=1024,
    )
    text = resp.choices[0].message.content.strip()
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("sql"):
            text = text[3:]
    return text.strip()
