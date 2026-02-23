import json
import os
import time

import httpx
from dotenv import load_dotenv
from openai import OpenAI

from db import get_meta, validate_select_sql

_rec_cache: dict = {"data": None, "ts": 0}
REC_CACHE_TTL = int(os.getenv("REC_CACHE_TTL", 3600))

load_dotenv()

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    http_client=httpx.Client(trust_env=False),
)


def _schema_context() -> str:
    meta = get_meta()
    return json.dumps(meta, ensure_ascii=False)


def generate_recommendations(force: bool = False) -> list[dict]:
    now = time.time()
    if not force and _rec_cache["data"] is not None and now - _rec_cache["ts"] < REC_CACHE_TTL:
        return _rec_cache["data"]

    ctx = _schema_context()
    resp = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "claude-opus-4-6-thinking"),
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a data analyst. Given a database schema, generate 4-5 recommended analytical queries. "
                    "Each query should reveal meaningful business insights.\n"
                    "Output JSON array: [{\"title\": \"...\", \"description\": \"...\", \"sql\": \"SELECT ...\"}]\n"
                    "Rules:\n"
                    "1. Only SELECT statements\n"
                    "2. Titles and descriptions in the SAME LANGUAGE as the data/column names\n"
                    "3. Queries should cover different analytical angles (trends, distributions, comparisons, rankings)\n"
                    "4. Output ONLY valid JSON, no other text"
                ),
            },
            {"role": "user", "content": f"Database schema:\n{ctx}"},
        ],
        max_tokens=2048,
    )
    text = resp.choices[0].message.content
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    result = json.loads(text.strip())
    _rec_cache["data"] = result
    _rec_cache["ts"] = time.time()
    return result


def nl_to_sql(question: str) -> str:
    ctx = _schema_context()
    resp = client.chat.completions.create(
        model=os.getenv("LLM_MODEL", "claude-opus-4-6-thinking"),
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a SQL expert. Given a database schema and a natural language question, "
                    "generate one executable SELECT SQL query.\n"
                    "Rules:\n"
                    "1. Only SELECT statements\n"
                    "2. Use proper JOINs based on foreign key relationships\n"
                    "3. Output ONLY the SQL query, no explanation, no markdown\n"
                    "4. If the question is not answerable by one SQL query over this schema, output exactly:\n"
                    "NO_SQL: <short Chinese reason>"
                ),
            },
            {"role": "user", "content": f"Database schema:\n{ctx}\n\nQuestion: {question}"},
        ],
        max_tokens=1024,
    )
    text = resp.choices[0].message.content.strip()
    print(f"[NL2SQL DEBUG] raw LLM response:\n{text}")
    print("[NL2SQL DEBUG] --- end raw ---")

    if text.upper().startswith("NO_SQL:"):
        reason = text.split(":", 1)[1].strip() or "This question is not suitable for direct SQL conversion."
        raise ValueError(reason)

    candidates: list[str] = []
    if "```" in text:
        for part in text.split("```")[1:]:
            cleaned = part.strip()
            if cleaned.lower().startswith("sql"):
                cleaned = cleaned[3:].strip()
            candidates.append(cleaned)
    candidates.append(text)

    for candidate in candidates:
        try:
            return validate_select_sql(candidate, require_from=True)
        except ValueError:
            continue

    upper = text.upper()
    for keyword in ("WITH", "SELECT"):
        idx = upper.find(keyword)
        if idx != -1:
            snippet = text[idx:].strip()
            return validate_select_sql(snippet, require_from=True)

    raise ValueError("LLM did not generate a valid SQL query for this question.")
