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
        if pre == 0:
            return 0
        return round((cur - pre) / abs(pre) * 100, 1)

    metrics = {
        "revenue": {"value": float(latest["revenue"]), "change": pct(latest["revenue"], prev["revenue"])},
        "net_income": {"value": float(latest["net_income"]), "change": pct(latest["net_income"], prev["net_income"])},
        "gross_margin": {"value": round(float(latest["gross_profit"] / latest["revenue"] * 100), 1)},
        "debt_ratio": {"value": round(float(latest["total_liabilities"] / latest["total_assets"] * 100), 1)},
    }

    # 趋势数据
    trends = {
        "labels": df.apply(lambda r: f"{int(r['year'])}-{r['quarter']}", axis=1).tolist(),
        "revenue": df["revenue"].tolist(),
        "net_income": df["net_income"].tolist(),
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

    return {"metrics": metrics, "trends": trends, "findings": findings}
