import { BarChart as RChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from "recharts";

const COLORS = ["#6FC2FF", "#FFD500", "#4DD4D0", "#FF6B6B"];

export function BarChartComp({ labels, datasets, summary }: { labels: string[]; datasets: { name: string; data: number[] }[]; summary?: string }) {
  const chartData = labels.map((l, i) => {
    const row: Record<string, any> = { name: l };
    datasets.forEach((ds) => { row[ds.name] = ds.data[i]; });
    return row;
  });

  return (
    <div style={{ marginBottom: 20, border: "2px solid #383838", padding: 16, background: "#fff", boxShadow: "3px 3px 0px #383838" }}>
      <ResponsiveContainer width="100%" height={300}>
        <RChart data={chartData}>
          <XAxis dataKey="name" fontSize={11} tick={{ fontWeight: 600 }} />
          <YAxis fontSize={11} tick={{ fontWeight: 600 }} />
          <Tooltip contentStyle={{ border: "2px solid #383838", borderRadius: 0, fontWeight: 600 }} />
          <Legend wrapperStyle={{ fontWeight: 700, fontSize: 12, textTransform: "uppercase" }} />
          {datasets.map((ds, i) => (
            <Bar key={ds.name} dataKey={ds.name} fill={COLORS[i % COLORS.length]} stroke="#383838" strokeWidth={1.5} />
          ))}
        </RChart>
      </ResponsiveContainer>
      {summary && <div style={{ color: "#666", fontSize: 13, lineHeight: 1.5, marginTop: 8, borderTop: "1px solid #e0e0e0", paddingTop: 8 }}>{summary}</div>}
    </div>
  );
}
