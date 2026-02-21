import pandas as pd
from io import BytesIO


def analyze(file_bytes: bytes, filename: str) -> dict:
    if filename.endswith(".csv"):
        df = pd.read_csv(BytesIO(file_bytes))
    else:
        df = pd.read_excel(BytesIO(file_bytes))

    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest

    def pct(cur, pre):
        return round((cur - pre) / abs(pre) * 100, 1) if pre != 0 else 0

    labels = df.apply(lambda r: f"{int(r['year'])}-{r['quarter']}", axis=1).tolist()

    metrics = {
        "revenue": {"value": float(latest["revenue"]), "change": pct(latest["revenue"], prev["revenue"])},
        "net_income": {"value": float(latest["net_income"]), "change": pct(latest["net_income"], prev["net_income"])},
        "gross_margin": {"value": round(float(latest["gross_profit"] / latest["revenue"] * 100), 1)},
        "debt_ratio": {"value": round(float(latest["total_liabilities"] / latest["total_assets"] * 100), 1)},
        "operating_cashflow": {"value": float(latest["operating_cashflow"]), "change": pct(latest["operating_cashflow"], prev["operating_cashflow"])},
    }

    # 成本结构（饼图用）
    cost_structure = [
        {"name": "营业成本", "value": float(latest["cost"])},
        {"name": "净利润", "value": float(latest["net_income"])},
        {"name": "其他费用", "value": float(latest["revenue"] - latest["cost"] - latest["net_income"])},
    ]

    # KPI 对比
    kpi_compare = [
        {"label": "营收", "current": f"¥{latest['revenue']:.0f}M", "previous": f"¥{prev['revenue']:.0f}M", "change": pct(latest["revenue"], prev["revenue"])},
        {"label": "净利润", "current": f"¥{latest['net_income']:.0f}M", "previous": f"¥{prev['net_income']:.0f}M", "change": pct(latest["net_income"], prev["net_income"])},
        {"label": "毛利", "current": f"¥{latest['gross_profit']:.0f}M", "previous": f"¥{prev['gross_profit']:.0f}M", "change": pct(latest["gross_profit"], prev["gross_profit"])},
        {"label": "经营现金流", "current": f"¥{latest['operating_cashflow']:.0f}M", "previous": f"¥{prev['operating_cashflow']:.0f}M", "change": pct(latest["operating_cashflow"], prev["operating_cashflow"])},
    ]

    # 迷你趋势（sparkline）
    sparklines = {
        "revenue": df["revenue"].tolist(),
        "net_income": df["net_income"].tolist(),
        "gross_margin": (df["gross_profit"] / df["revenue"] * 100).round(1).tolist(),
    }

    trends = {
        "labels": labels,
        "revenue": df["revenue"].tolist(),
        "net_income": df["net_income"].tolist(),
        "gross_profit": df["gross_profit"].tolist(),
        "operating_cashflow": df["operating_cashflow"].tolist(),
        "capex": df["capex"].tolist(),
    }

    # 风险检测
    findings = []
    if metrics["gross_margin"]["value"] < 20:
        findings.append("毛利率低于20%，盈利能力承压")
    if metrics["debt_ratio"]["value"] > 45:
        findings.append(f"负债率 {metrics['debt_ratio']['value']}%，偏高，需关注偿债能力")
    if metrics["net_income"]["change"] < 0:
        findings.append("净利润环比下滑，需关注成本控制")
    if len(df) >= 4:
        recent_capex = df["capex"].tail(4).sum()
        recent_ocf = df["operating_cashflow"].tail(4).sum()
        if recent_capex > recent_ocf * 0.8:
            findings.append("资本开支占经营现金流比例过高")
    if latest["net_income"] < 0:
        findings.append("净利润为负，企业处于亏损状态")

    return {
        "metrics": metrics,
        "trends": trends,
        "findings": findings,
        "cost_structure": cost_structure,
        "kpi_compare": kpi_compare,
        "sparklines": sparklines,
    }
