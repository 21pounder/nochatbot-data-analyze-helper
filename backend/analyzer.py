import pandas as pd
import json
from io import BytesIO

MAX_ROWS = 30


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


def _is_sequential(series: pd.Series) -> bool:
    """Check if a column looks like ordered time/sequence data."""
    s = series.astype(str)
    # Date-like patterns
    for fmt in ["%Y-%m-%d", "%Y-%m", "%Y/%m/%d", "%Y%m%d"]:
        try:
            pd.to_datetime(s, format=fmt)
            return True
        except Exception:
            continue
    # Monotonic numeric index
    if series.dtype.kind in "iuf" and series.is_monotonic_increasing:
        return True
    return False


def _detect_percentage_cols(df: pd.DataFrame, numeric_cols: list) -> list:
    """Find columns that are likely percentages/ratios."""
    hints = {"rate", "ratio", "percent", "pct", "score", "margin", "%", "proportion"}
    pct = []
    for col in numeric_cols:
        s = df[col].dropna()
        if len(s) == 0 or s.min() < 0 or s.max() > 100:
            continue
        name_lower = col.lower()
        # Must have a hint in name, or have non-integer fractional values
        if any(h in name_lower for h in hints) or (s.max() > 10 and not (s == s.astype(int)).all()):
            pct.append(col)
    return pct


def _recommend(df, numeric_cols, categorical_cols, label_col) -> list:
    """Generate visualization recommendations based on data characteristics."""
    recs = []
    is_seq = label_col and _is_sequential(df[label_col])

    # 1) Time-series / sequential → LineChart
    if is_seq and numeric_cols:
        cols = numeric_cols[:3]
        recs.append({
            "chart": "LineChart",
            "reason": f"Sequential labels ({label_col}) with numeric trends",
            "columns": cols,
        })

    # 2) Few categories + numeric → BarChart for comparison
    for cat_col in categorical_cols:
        n_unique = df[cat_col].nunique()
        if 2 <= n_unique <= 8 and numeric_cols:
            agg = df.groupby(cat_col)[numeric_cols[0]].sum()
            recs.append({
                "chart": "BarChart",
                "reason": f"{cat_col} has {n_unique} categories, good for comparison",
                "group_col": cat_col,
                "value_col": numeric_cols[0],
                "data": {str(k): round(float(v), 2) for k, v in agg.items()},
            })
            break  # only first suitable

    # 3) Few categories that sum to meaningful total → PieChart
    for cat_col in categorical_cols:
        n_unique = df[cat_col].nunique()
        if 2 <= n_unique <= 6 and numeric_cols:
            agg = df.groupby(cat_col)[numeric_cols[0]].sum()
            if (agg > 0).all():
                recs.append({
                    "chart": "PieChart",
                    "reason": f"{cat_col} ({n_unique} groups) composition of {numeric_cols[0]}",
                    "data": [{"name": str(k), "value": round(float(v), 2)} for k, v in agg.items()],
                })
                break

    # 4) Percentage columns → ProgressBar
    pct_cols = _detect_percentage_cols(df, numeric_cols)
    for col in pct_cols[:2]:
        latest = round(float(df[col].iloc[-1]), 1)
        recs.append({
            "chart": "ProgressBar",
            "reason": f"{col} is in 0-100 range (percentage/ratio)",
            "column": col,
            "value": latest,
        })

    # 5) If no sequential data but multiple numeric cols → BarChart comparison
    if not is_seq and len(numeric_cols) >= 2 and not any(r["chart"] == "BarChart" for r in recs):
        recs.append({
            "chart": "BarChart",
            "reason": "Compare numeric column averages",
            "data": {col: round(float(df[col].mean()), 2) for col in numeric_cols[:5]},
        })

    return recs


def analyze(file_bytes: bytes, filename: str) -> dict:
    return analyze_frame(read_file(file_bytes, filename), filename)


def analyze_frame(df: pd.DataFrame, filename: str) -> dict:
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    categorical_cols = df.select_dtypes(exclude="number").columns.tolist()

    label_col = categorical_cols[0] if categorical_cols else None
    labels = df[label_col].astype(str).tolist() if label_col else list(range(len(df)))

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

    # Correlations
    correlations = []
    if len(numeric_cols) >= 2:
        corr = df[numeric_cols].corr()
        for i, c1 in enumerate(numeric_cols):
            for c2 in numeric_cols[i + 1:]:
                v = round(float(corr.loc[c1, c2]), 3)
                if abs(v) > 0.5:
                    correlations.append({"col1": c1, "col2": c2, "value": v})

    # Smart recommendations
    recommendations = _recommend(df, numeric_cols, categorical_cols, label_col)

    return {
        "filename": filename,
        "row_count": len(df),
        "columns": {"numeric": numeric_cols, "categorical": categorical_cols},
        "labels": labels,
        "summary": summary,
        "correlations": correlations,
        "recommendations": recommendations,
        "sample_rows": df.head(3).to_dict(orient="records"),
    }
