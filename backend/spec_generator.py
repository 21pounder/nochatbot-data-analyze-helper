def generate_spec(analysis: dict) -> dict:
    summary = analysis["summary"]
    labels = analysis["labels"]
    numeric_cols = analysis["columns"]["numeric"]
    recs = analysis.get("recommendations", [])
    filename = analysis.get("filename", "Data")

    elements = {
        "root": {
            "type": "Section",
            "props": {"title": f"Analysis: {filename}"},
            "children": ["stats-row"],
        },
    }

    # Metric cards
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

    # Build charts from recommendations
    chart_idx = 0
    for rec in recs:
        cid = f"chart-{chart_idx}"
        chart_idx += 1

        if rec["chart"] == "LineChart":
            cols = rec["columns"]
            elements[cid] = {
                "type": "LineChart",
                "props": {
                    "title": rec["reason"],
                    "labels": labels,
                    "datasets": [{"name": c, "data": summary[c]["trend"]} for c in cols if "trend" in summary.get(c, {})],
                },
            }
        elif rec["chart"] == "BarChart":
            data = rec.get("data", {})
            elements[cid] = {
                "type": "BarChart",
                "props": {
                    "title": rec["reason"],
                    "labels": list(data.keys()),
                    "datasets": [{"name": "Value", "data": list(data.values())}],
                },
            }
        elif rec["chart"] == "PieChart":
            elements[cid] = {
                "type": "PieChart",
                "props": {"title": rec["reason"], "data": rec["data"]},
            }
        elif rec["chart"] == "ProgressBar":
            elements[cid] = {
                "type": "ProgressBar",
                "props": {"label": rec["column"], "value": rec["value"]},
            }
        else:
            continue

        elements["root"]["children"].append(cid)

    # Data table
    sample = analysis.get("sample_rows", [])
    if sample:
        cols = list(sample[0].keys())
        rows = [[r.get(c, "") for c in cols] for r in sample]
        elements["table"] = {"type": "DataTable", "props": {"columns": cols, "rows": rows}}
        elements["root"]["children"].append("table")

    return {"root": "root", "elements": elements}
