export function ProgressBar({ label, value, max, color, summary }: { label: string; value: number; max?: number; color?: string; summary?: string }) {
  const pct = Math.min(100, (value / (max || 100)) * 100);
  return (
    <div style={{ marginBottom: 12 }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, fontWeight: 600, marginBottom: 4 }}>
        <span>{label}</span>
        <span>{pct.toFixed(1)}%</span>
      </div>
      <div style={{ height: 20, border: "2px solid #383838", background: "#F4EFEA" }}>
        <div style={{ height: "100%", width: `${pct}%`, background: color || "#6FC2FF", transition: "width 0.6s ease" }} />
      </div>
      {summary && <div style={{ color: "#666", fontSize: 13, lineHeight: 1.5, marginTop: 4 }}>{summary}</div>}
    </div>
  );
}
