export function DataTable({ labels, revenue, net_income }: { labels: string[]; revenue: number[]; net_income: number[] }) {
  const cellStyle = { padding: "10px 12px", borderBottom: "1.5px solid #383838" };
  return (
    <div style={{ border: "2px solid #383838", background: "#fff", boxShadow: "3px 3px 0px #383838", overflow: "auto" }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
        <thead>
          <tr style={{ background: "#F4EFEA" }}>
            <th style={{ ...cellStyle, textAlign: "left", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.1em" }}>期间</th>
            <th style={{ ...cellStyle, textAlign: "right", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.1em" }}>营收</th>
            <th style={{ ...cellStyle, textAlign: "right", fontWeight: 700, fontSize: 11, textTransform: "uppercase", letterSpacing: "0.1em" }}>净利润</th>
          </tr>
        </thead>
        <tbody>
          {labels.map((l, i) => (
            <tr key={l} style={{ transition: "background 0.1s" }} onMouseEnter={e => e.currentTarget.style.background = "#F4EFEA"} onMouseLeave={e => e.currentTarget.style.background = "#fff"}>
              <td style={{ ...cellStyle, fontWeight: 600 }}>{l}</td>
              <td style={{ ...cellStyle, textAlign: "right" }}>{revenue[i]}</td>
              <td style={{ ...cellStyle, textAlign: "right" }}>{net_income[i]}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
