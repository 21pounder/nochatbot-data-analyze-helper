def generate_spec(analysis: dict) -> dict:
    m = analysis["metrics"]
    t = analysis["trends"]
    findings = analysis["findings"]
    cost = analysis.get("cost_structure", [])
    kpi = analysis.get("kpi_compare", [])
    spark = analysis.get("sparklines", {})

    elements = {
        "root": {
            "type": "Section",
            "props": {"title": "财务健康诊断"},
            "children": ["stats-row", "alert-box", "charts-row", "kpi", "table"],
        },
        "stats-row": {
            "type": "MetricGroup",
            "children": ["s-rev", "s-income", "s-margin", "s-debt"],
        },
        "s-rev": {
            "type": "StatCard",
            "props": {"label": "营收", "value": f"¥{m['revenue']['value']:.0f}M", "trend": f"{m['revenue']['change']:+.1f}%", "sparkline": spark.get("revenue", [])},
        },
        "s-income": {
            "type": "StatCard",
            "props": {"label": "净利润", "value": f"¥{m['net_income']['value']:.0f}M", "trend": f"{m['net_income']['change']:+.1f}%", "sparkline": spark.get("net_income", [])},
        },
        "s-margin": {
            "type": "Metric",
            "props": {"label": "毛利率", "value": f"{m['gross_margin']['value']}%"},
        },
        "s-debt": {
            "type": "Metric",
            "props": {"label": "负债率", "value": f"{m['debt_ratio']['value']}%"},
        },
        "alert-box": {
            "type": "AlertCard",
            "props": {"level": "warning" if findings else "success", "findings": findings or ["各项指标健康"]},
        },
        "charts-row": {
            "type": "Row",
            "children": ["col-line", "col-pie"],
        },
        "col-line": {
            "type": "Column",
            "props": {"flex": 2},
            "children": ["line-chart"],
        },
        "line-chart": {
            "type": "LineChart",
            "props": {"title": "营收与利润趋势", "labels": t["labels"], "datasets": [
                {"name": "营收", "data": t["revenue"]},
                {"name": "净利润", "data": t["net_income"]},
            ]},
        },
        "col-pie": {
            "type": "Column",
            "props": {"flex": 1},
            "children": ["pie-chart"],
        },
        "pie-chart": {
            "type": "PieChart",
            "props": {"title": "成本结构", "data": cost},
        },
        "kpi": {
            "type": "KPICompare",
            "props": {"items": kpi},
        },
        "table": {
            "type": "DataTable",
            "props": {"labels": t["labels"], "revenue": t["revenue"], "net_income": t["net_income"]},
        },
    }

    return {"root": "root", "elements": elements}
