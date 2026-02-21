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
            ds = [{"name": c, "data": summary[c]["trend"]} for c in cols if "trend" in summary.get(c, {})]
            vals = [summary[c] for c in cols if c in summary]
            s_text = ", ".join(f"{c}: avg {summary[c]['mean']}" for c in cols if c in summary) if vals else ""
            elements[cid] = {
                "type": "LineChart",
                "props": {
                    "title": rec["reason"],
                    "labels": labels,
                    "datasets": ds,
                    "summary": s_text,
                },
            }
        elif rec["chart"] == "BarChart":
            data = rec.get("data", {})
            top = max(data, key=data.get) if data else ""
            s_text = f"{top} has the highest value ({data[top]})" if top else ""
            elements[cid] = {
                "type": "BarChart",
                "props": {
                    "title": rec["reason"],
                    "labels": list(data.keys()),
                    "datasets": [{"name": "Value", "data": list(data.values())}],
                    "summary": s_text,
                },
            }
        elif rec["chart"] == "PieChart":
            top = max(rec["data"], key=lambda x: x["value"]) if rec.get("data") else None
            s_text = f"{top['name']} accounts for the largest share ({top['value']})" if top else ""
            elements[cid] = {
                "type": "PieChart",
                "props": {"title": rec["reason"], "data": rec["data"], "summary": s_text},
            }
        elif rec["chart"] == "ProgressBar":
            elements[cid] = {
                "type": "ProgressBar",
                "props": {"label": rec["column"], "value": rec["value"], "summary": f"Current value: {rec['value']}%"},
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
