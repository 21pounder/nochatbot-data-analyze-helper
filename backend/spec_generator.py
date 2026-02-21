def generate_spec(analysis: dict) -> dict:
    summary = analysis["summary"]
    labels = analysis["labels"]
    distributions = analysis["distributions"]
    numeric_cols = analysis["columns"]["numeric"]
    filename = analysis.get("filename", "Data")

    elements = {
        "root": {
            "type": "Section",
            "props": {"title": f"Analysis: {filename}"},
            "children": ["stats-row", "charts-row"],
        },
    }

    # Metric cards for numeric columns (top 4)
    stat_ids = []
    for i, col in enumerate(numeric_cols[:4]):
        s = summary[col]
        sid = f"stat-{i}"
        stat_ids.append(sid)
        props = {"label": col, "value": str(s["mean"])}
        if "trend" in s:
            props["sparkline"] = s["trend"]
            elements[sid] = {"type": "StatCard", "props": props}
        else:
            elements[sid] = {"type": "Metric", "props": props}

    if stat_ids:
        elements["stats-row"] = {"type": "MetricGroup", "children": stat_ids}

    # Charts row
    chart_children = []

    # Line chart for first 2 numeric cols with trends
    trend_cols = [c for c in numeric_cols if "trend" in summary[c]][:2]
    if trend_cols:
        elements["col-line"] = {"type": "Column", "props": {"flex": 2}, "children": ["line-chart"]}
        elements["line-chart"] = {
            "type": "LineChart",
            "props": {
                "title": "Trends",
                "labels": labels,
                "datasets": [{"name": c, "data": summary[c]["trend"]} for c in trend_cols],
            },
        }
        chart_children.append("col-line")

    # Pie chart for first categorical distribution
    if distributions:
        first_cat = list(distributions.keys())[0]
        elements["col-pie"] = {"type": "Column", "props": {"flex": 1}, "children": ["pie-chart"]}
        elements["pie-chart"] = {
            "type": "PieChart",
            "props": {"title": first_cat, "data": distributions[first_cat]},
        }
        chart_children.append("col-pie")

    if chart_children:
        elements["charts-row"] = {"type": "Row", "children": chart_children}

    # Data table from sample rows
    sample = analysis.get("sample_rows", [])
    if sample:
        cols = list(sample[0].keys())
        rows = [[r.get(c, "") for c in cols] for r in sample]
        elements["table"] = {"type": "DataTable", "props": {"columns": cols, "rows": rows}}
        elements["root"]["children"].append("table")

    return {"root": "root", "elements": elements}
