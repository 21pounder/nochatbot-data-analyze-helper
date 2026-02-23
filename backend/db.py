import os
import json
import re
import pymysql
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

META_PATH = os.path.join(os.path.dirname(__file__), "db_meta.json")
FORBIDDEN_SQL_PATTERN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|GRANT|REVOKE)\b",
    flags=re.IGNORECASE,
)


def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", ""),
        charset="utf8mb4",
    )


def scan_schema():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SHOW TABLES")
    tables = [row[0] for row in cur.fetchall()]

    meta = {"database": os.getenv("DB_NAME", ""), "tables": [], "relationships": []}

    for table in tables:
        cur.execute(f"SELECT COUNT(*) FROM `{table}`")
        row_count = cur.fetchone()[0]

        cur.execute(f"DESCRIBE `{table}`")
        columns = []
        for col in cur.fetchall():
            columns.append({
                "name": col[0], "type": col[1],
                "primary_key": col[3] == "PRI", "nullable": col[2] == "YES",
            })

        # sample values
        cur.execute(f"SELECT * FROM `{table}` LIMIT 3")
        sample_rows = cur.fetchall()
        for i, c in enumerate(columns):
            c["sample"] = [row[i] for row in sample_rows if row[i] is not None]

        # foreign keys
        cur.execute(
            "SELECT COLUMN_NAME, REFERENCED_TABLE_NAME, REFERENCED_COLUMN_NAME "
            "FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE "
            "WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s AND REFERENCED_TABLE_NAME IS NOT NULL",
            (os.getenv("DB_NAME"), table),
        )
        for fk in cur.fetchall():
            meta["relationships"].append({"from": f"{table}.{fk[0]}", "to": f"{fk[1]}.{fk[2]}"})

        meta["tables"].append({"name": table, "row_count": row_count, "columns": columns})

    cur.close()
    conn.close()

    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2, default=str)

    return meta


def get_meta():
    if os.path.exists(META_PATH):
        with open(META_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return scan_schema()


def normalize_sql(sql: str) -> str:
    stripped = (sql or "").strip().rstrip(";").strip()
    # Remove leading SQL comments before validation.
    cleaned = re.sub(r"^(--[^\n]*\n|/\*.*?\*/\s*)*", "", stripped, flags=re.DOTALL).strip()
    return cleaned


def validate_select_sql(sql: str, require_from: bool = False) -> str:
    cleaned = normalize_sql(sql)
    if not cleaned:
        raise ValueError("SQL is empty")
    if ";" in cleaned:
        raise ValueError("Multiple SQL statements are not allowed")

    first_word = cleaned.split()[0].upper() if cleaned.split() else ""
    if first_word not in ("SELECT", "WITH"):
        raise ValueError("Only SELECT queries are allowed")

    if FORBIDDEN_SQL_PATTERN.search(cleaned):
        raise ValueError("Only read-only SELECT queries are allowed")

    # Reject placeholder outputs often produced by LLMs.
    if re.search(r"\bSELECT\s+statement\.?\b", cleaned, flags=re.IGNORECASE):
        raise ValueError("LLM returned a placeholder SQL instead of a real query")

    if require_from and first_word == "SELECT" and "FROM" not in cleaned.upper():
        raise ValueError("Generated SQL must include a FROM clause")

    return cleaned


def execute_query(sql: str) -> pd.DataFrame:
    cleaned = validate_select_sql(sql)

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(cleaned)
            rows = cur.fetchmany(5000)
            columns = [desc[0] for desc in (cur.description or [])]
        return pd.DataFrame(rows, columns=columns)
    finally:
        conn.close()
