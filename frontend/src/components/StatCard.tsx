export function StatCard({ label, value, trend, sparkline }: { label: string; value: string; trend?: string; sparkline?: number[] }) {
  const isUp = trend?.startsWith("+");
  const isDown = trend?.startsWith("-");
  const trendBg = isUp ? "#4DD4D0" : isDown ? "#FF6B6B" : "#E0E0E0";
  const max = sparkline ? Math.max(...sparkline) : 0;

  return (
    <div style={{ flex: 1, minWidth: 180, background: "#fff", border: "2px solid #383838", padding: 16, boxShadow: "3px 3px 0px #383838" }}>
      <div style={{ fontSize: 11, fontWeight: 700, textTransform: "uppercase", letterSpacing: "0.1em", color: "#666", marginBottom: 6 }}>{label}</div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <div style={{ fontSize: 26, fontWeight: 700, letterSpacing: "-0.02em" }}>{value}</div>
          {trend && (
            <span style={{ display: "inline-block", marginTop: 6, background: trendBg, border: "1.5px solid #383838", padding: "1px 8px", fontSize: 11, fontWeight: 700 }}>
              {isUp ? "▲" : isDown ? "▼" : "—"} {trend}
            </span>
          )}
        </div>
        {sparkline && sparkline.length > 0 && (
          <div style={{ display: "flex", alignItems: "flex-end", gap: 2, height: 36 }}>
            {sparkline.map((v, i) => (
              <div key={i} style={{ width: 6, background: "#6FC2FF", border: "1px solid #383838", height: `${(v / max) * 100}%`, minHeight: 2 }} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
