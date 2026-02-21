export function AlertCard({ level, findings }: { level: string; findings: string[] }) {
  const isWarning = level === "warning";
  const bg = isWarning ? "#FFD500" : "#4DD4D0";
  return (
    <div style={{ background: bg, border: "2px solid #383838", padding: 16, marginBottom: 20, boxShadow: "3px 3px 0px #383838" }}>
      <div style={{ fontWeight: 700, fontSize: 13, textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 10 }}>
        {isWarning ? "⚠ 关键发现" : "✓ 状态良好"}
      </div>
      <ul style={{ margin: 0, paddingLeft: 20 }}>
        {findings.map((f, i) => <li key={i} style={{ marginBottom: 4, fontSize: 14 }}>{f}</li>)}
      </ul>
    </div>
  );
}
