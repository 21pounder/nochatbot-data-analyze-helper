import pandas as pd
import json
from io import BytesIO

MAX_ROWS = 30
MAX_CAT_COLS = 5
MAX_CAT_VALUES = 10


def read_file(file_bytes: bytes, filename: str) -> pd.DataFrame:
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext == "csv":
        return pd.read_csv(BytesIO(file_bytes))
    if ext == "tsv":
        return pd.read_csv(BytesIO(file_bytes), sep="\t")
    if ext == "json":
        data = json.loads(file_bytes)
        return pd.DataFrame(data) if isinstance(data, list) else pd.DataFrame([data])
    return pd.read_excel(BytesIO(file_bytes))


def analyze(file_bytes: bytes, filename: str) -> dict:
    df = read_file(file_bytes, filename)

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = df.select_dtypes(exclude="number").columns.tolist()

    # Labels: first non-numeric column or row index
    label_col = categorical_cols[0] if categorical_cols else None
    labels = df[label_col].astype(str).tolist() if label_col else list(range(len(df)))

    # Truncate for display
    if len(labels) > MAX_ROWS:
        labels = labels[-MAX_ROWS:]
        df_tail = df.tail(MAX_ROWS)
    else:
        df_tail = df

    # Numeric summary + trends
    summary = {}
    for col in numeric_cols:
        s = df[col].dropna()
        summary[col] = {
            "mean": round(float(s.mean()), 2),
            "min": round(float(s.min()), 2),
            "max": round(float(s.max()), 2),
            "sum": round(float(s.sum()), 2),
        }
        if len(s) > 1:
            summary[col]["trend"] = [round(float(x), 2) for x in df_tail[col].dropna().tolist()]

    # Categorical distributions
    distributions = {}
    for col in categorical_cols[:MAX_CAT_COLS]:
        dist = df[col].value_counts().head(MAX_CAT_VALUES)
        distributions[col] = [{"name": str(k), "value": int(v)} for k, v in dist.items()]

    # Strong correlations
    correlations = []
    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr()
        for i, c1 in enumerate(numeric_cols):
            for c2 in numeric_cols[i + 1:]:
                v = round(float(corr.loc[c1, c2]), 3)
                if abs(v) > 0.5:
                    correlations.append({"col1": c1, "col2": c2, "value": v})

    return {
        "filename": filename,
        "row_count": len(df),
        "columns": {"numeric": numeric_cols, "categorical": categorical_cols},
        "labels": labels,
        "summary": summary,
        "distributions": distributions,
        "correlations": correlations,
        "sample_rows": df.head(3).to_dict(orient="records"),
    }
