export function Metric({ label, value, trend }: { label: string; value: string; trend?: string }) {
  const isUp = trend?.startsWith("+");
  const isDown = trend?.startsWith("-");
  const trendBg = isUp ? "#4DD4D0" : isDown ? "#FF6B6B" : "#E0E0E0";
  return (
    <div style={{ flex: 1, minWidth: 140, background: "#fff", border: "2px solid #383838", padding: 16, boxShadow: "3px 3px 0px #383838" }}>
      <div style={{ fontSize: 11, fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.1em", color: "#666", marginBottom: 8 }}>{label}</div>
      <div style={{ fontSize: 28, fontWeight: 700, letterSpacing: "-0.02em" }}>{value}</div>
      {trend && (
        <span style={{ display: "inline-block", marginTop: 8, background: trendBg, border: "1.5px solid #383838", padding: "2px 8px", fontSize: 12, fontWeight: 700 }}>
          {trend}
        </span>
      )}
    </div>
  );
}
