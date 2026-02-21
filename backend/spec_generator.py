def generate_spec(analysis: dict) -> dict:
    m = analysis["metrics"]
    t = analysis["trends"]
    findings = analysis["findings"]

    elements = {
        "root": {
            "type": "Section",
            "props": {"title": "财务健康诊断"},
            "children": ["metrics-row", "alert-box", "chart", "table"],
        },
        "metrics-row": {
            "type": "MetricGroup",
            "children": ["m-revenue", "m-income", "m-margin", "m-debt"],
        },
        "m-revenue": {
            "type": "Metric",
            "props": {"label": "营收", "value": f"¥{m['revenue']['value']:.0f}M", "trend": f"{m['revenue']['change']:+.1f}%"},
        },
        "m-income": {
            "type": "Metric",
            "props": {"label": "净利润", "value": f"¥{m['net_income']['value']:.0f}M", "trend": f"{m['net_income']['change']:+.1f}%"},
        },
        "m-margin": {
            "type": "Metric",
            "props": {"label": "毛利率", "value": f"{m['gross_margin']['value']}%"},
        },
        "m-debt": {
            "type": "Metric",
            "props": {"label": "负债率", "value": f"{m['debt_ratio']['value']}%"},
        },
        "alert-box": {
            "type": "AlertCard",
            "props": {"level": "warning" if findings else "success", "findings": findings or ["各项指标健康"]},
        },
        "chart": {
            "type": "BarChart",
            "props": {"labels": t["labels"], "datasets": [
                {"name": "营收", "data": t["revenue"]},
                {"name": "净利润", "data": t["net_income"]},
            ]},
        },
        "table": {
            "type": "DataTable",
            "props": {"labels": t["labels"], "revenue": t["revenue"], "net_income": t["net_income"]},
        },
    }

    return {"root": "root", "elements": elements}
