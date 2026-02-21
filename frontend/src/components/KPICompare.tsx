export function KPICompare({ items }: { items: { label: string; current: string; previous: string; change: number }[] }) {
  return (
    <div style={{ border: "2px solid #383838", background: "#fff", boxShadow: "3px 3px 0px #383838", marginBottom: 20, overflow: "auto" }}>
      <div style={{ padding: "10px 16px", background: "#F4EFEA", borderBottom: "2px solid #383838", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.1em" }}>
        KPI 对比
      </div>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
        <thead>
          <tr style={{ borderBottom: "1.5px solid #383838" }}>
            <th style={{ padding: "8px 12px", textAlign: "left", fontWeight: 700, fontSize: 11, textTransform: "uppercase" }}>指标</th>
            <th style={{ padding: "8px 12px", textAlign: "right", fontWeight: 700, fontSize: 11, textTransform: "uppercase" }}>当期</th>
            <th style={{ padding: "8px 12px", textAlign: "right", fontWeight: 700, fontSize: 11, textTransform: "uppercase" }}>上期</th>
            <th style={{ padding: "8px 12px", textAlign: "right", fontWeight: 700, fontSize: 11, textTransform: "uppercase" }}>变动</th>
          </tr>
        </thead>
        <tbody>
          {items.map((it) => {
            const up = it.change >= 0;
            return (
              <tr key={it.label} style={{ borderBottom: "1px solid #E0E0E0" }}>
                <td style={{ padding: "8px 12px", fontWeight: 600 }}>{it.label}</td>
                <td style={{ padding: "8px 12px", textAlign: "right" }}>{it.current}</td>
                <td style={{ padding: "8px 12px", textAlign: "right", color: "#666" }}>{it.previous}</td>
                <td style={{ padding: "8px 12px", textAlign: "right" }}>
                  <span style={{ background: up ? "#4DD4D0" : "#FF6B6B", border: "1.5px solid #383838", padding: "1px 8px", fontSize: 12, fontWeight: 700 }}>
                    {up ? "▲" : "▼"} {Math.abs(it.change).toFixed(1)}%
                  </span>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
