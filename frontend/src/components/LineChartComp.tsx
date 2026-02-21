import { LineChart as RLine, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from "recharts";

const COLORS = ["#6FC2FF", "#FFD500", "#4DD4D0", "#FF6B6B", "#FF9500"];

export function LineChartComp({ labels, datasets, title, summary }: { labels: string[]; datasets: { name: string; data: number[] }[]; title?: string; summary?: string }) {
  const chartData = labels.map((l, i) => {
    const row: Record<string, any> = { name: l };
    datasets.forEach((ds) => { row[ds.name] = ds.data[i]; });
    return row;
  });

  return (
    <div style={{ marginBottom: 20, border: "2px solid #383838", padding: 16, background: "#fff", boxShadow: "3px 3px 0px #383838" }}>
      {title && <div style={{ fontWeight: 700, fontSize: 13, textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 12 }}>{title}</div>}
      <ResponsiveContainer width="100%" height={400}>
        <RLine data={chartData}>
          <XAxis dataKey="name" fontSize={11} tick={{ fontWeight: 600 }} />
          <YAxis fontSize={11} tick={{ fontWeight: 600 }} />
          <Tooltip contentStyle={{ border: "2px solid #383838", borderRadius: 0, fontWeight: 600 }} />
          <Legend wrapperStyle={{ fontWeight: 700, fontSize: 12, textTransform: "uppercase" }} />
          {datasets.map((ds, i) => (
            <Line key={ds.name} type="monotone" dataKey={ds.name} stroke={COLORS[i % COLORS.length]} strokeWidth={2.5} dot={{ r: 3, strokeWidth: 2 }} />
          ))}
        </RLine>
      </ResponsiveContainer>
      {summary && <div style={{ color: "#666", fontSize: 13, lineHeight: 1.5, marginTop: 8, borderTop: "1px solid #e0e0e0", paddingTop: 8 }}>{summary}</div>}
    </div>
  );
}
