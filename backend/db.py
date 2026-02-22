import os
import json
import pymysql
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

META_PATH = os.path.join(os.path.dirname(__file__), "db_meta.json")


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
        col_names = [c["name"] for c in columns]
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


def execute_query(sql: str) -> pd.DataFrame:
    stripped = sql.strip().rstrip(";").strip()
    if not stripped.upper().startswith("SELECT"):
        raise ValueError("Only SELECT queries are allowed")

    conn = get_connection()
    try:
        df = pd.read_sql(sql, conn)
        return df.head(5000)
    finally:
        conn.close()
