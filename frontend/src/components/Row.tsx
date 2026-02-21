import type { ReactNode } from "react";

export function Row({ gap, children }: { gap?: number; children?: ReactNode }) {
  return <div style={{ display: "flex", gap: gap ?? 16, flexWrap: "wrap", marginBottom: 20 }}>{children}</div>;
}

export function Column({ flex, children }: { flex?: number; children?: ReactNode }) {
  return <div style={{ flex: flex ?? 1, minWidth: 0 }}>{children}</div>;
}
