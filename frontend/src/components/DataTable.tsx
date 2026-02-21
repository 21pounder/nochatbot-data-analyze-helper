export function DataTable({ columns, rows }: { columns: string[]; rows: (string | number)[][] }) {
  const cellStyle = { padding: "10px 12px", borderBottom: "1.5px solid #383838" };
  return (
    <div style={{ border: "2px solid #383838", background: "#fff", boxShadow: "3px 3px 0px #383838", overflow: "auto" }}>
      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
        <thead>
          <tr style={{ background: "#F4EFEA" }}>
            {columns.map((col) => (
              <th key={col} style={{ ...cellStyle, textAlign: "left", fontWeight: 700, fontSize: 11, textTransform: "uppercase" as const, letterSpacing: "0.1em" }}>{col}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, i) => (
            <tr key={i} style={{ transition: "background 0.1s" }} onMouseEnter={e => e.currentTarget.style.background = "#F4EFEA"} onMouseLeave={e => e.currentTarget.style.background = "#fff"}>
              {row.map((cell, j) => (
                <td key={j} style={{ ...cellStyle, textAlign: typeof cell === "number" ? "right" : "left" }}>{cell}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
