import type { ReactNode } from "react";

export function MetricGroup({ children }: { children?: ReactNode }) {
  return <div style={{ display: "flex", gap: 16, flexWrap: "wrap", marginBottom: 24 }}>{children}</div>;
}
