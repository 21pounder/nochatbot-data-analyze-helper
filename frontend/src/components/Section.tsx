import type { ReactNode } from "react";

export function Section({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div style={{ background: "#fff", border: "2px solid #383838", padding: 24, boxShadow: "4px 4px 0px #383838", marginBottom: 20 }}>
      <h1 style={{ fontSize: 22, fontWeight: 700, textTransform: "uppercase", letterSpacing: "-0.01em", paddingBottom: 12, borderBottom: "2px solid #383838", marginBottom: 20 }}>{title}</h1>
      {children}
    </div>
  );
}
