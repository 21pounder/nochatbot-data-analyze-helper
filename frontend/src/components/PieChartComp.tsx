import { PieChart as RPie, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from "recharts";

const COLORS = ["#6FC2FF", "#FFD500", "#4DD4D0", "#FF6B6B", "#FF9500", "#383838"];

export function PieChartComp({ data, title, summary }: { data: { name: string; value: number }[]; title?: string; summary?: string }) {
  return (
    <div style={{ marginBottom: 20, border: "2px solid #383838", padding: 16, background: "#fff", boxShadow: "3px 3px 0px #383838" }}>
      {title && <div style={{ fontWeight: 700, fontSize: 13, textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 12 }}>{title}</div>}
      <ResponsiveContainer width="100%" height={400}>
        <RPie>
          <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={140} stroke="#383838" strokeWidth={2}>
            {data.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
          </Pie>
          <Tooltip contentStyle={{ border: "2px solid #383838", borderRadius: 0, fontWeight: 600 }} />
          <Legend wrapperStyle={{ fontWeight: 700, fontSize: 12, textTransform: "uppercase" }} />
        </RPie>
      </ResponsiveContainer>
      {summary && <div style={{ color: "#666", fontSize: 13, lineHeight: 1.5, marginTop: 8, borderTop: "1px solid #e0e0e0", paddingTop: 8 }}>{summary}</div>}
    </div>
  );
}
