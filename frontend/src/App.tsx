import { useState, useRef } from "react";
import { Renderer } from "./components/Renderer";
import type { Spec } from "./components/Renderer";
import { registry } from "./components/registry";
import "./App.css";

function App() {
  const [spec, setSpec] = useState<Spec | null>(null);
  const [loading, setLoading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  async function handleUpload(file: File) {
    setLoading(true);
    const form = new FormData();
    form.append("file", file);
    try {
      const res = await fetch("http://localhost:8000/analyze", { method: "POST", body: form });
      const data = await res.json();
      setSpec(data.spec);
    } catch {
      alert("分析失败，请确认后端已启动");
    }
    setLoading(false);
  }

  if (!spec) {
    return (
      <div style={{ minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", background: "#F4EFEA" }}>
        <div style={{ textAlign: "center", background: "#fff", border: "2px solid #383838", padding: "48px 40px", boxShadow: "6px 6px 0px #383838" }}>
          <div style={{ display: "inline-block", background: "#FFD500", border: "2px solid #383838", padding: "4px 12px", fontSize: 12, fontWeight: 700, letterSpacing: "0.1em", textTransform: "uppercase", marginBottom: 16 }}>
            DATA ANALYTICS
          </div>
          <h1 style={{ fontSize: 32, fontWeight: 700, letterSpacing: "-0.02em", marginBottom: 8 }}>智能分析工作台</h1>
          <p style={{ color: "#666", marginBottom: 32, fontSize: 16 }}>上传财务数据，自动生成分析仪表盘</p>
          <input ref={fileRef} type="file" accept=".csv,.xlsx,.xls" hidden onChange={(e) => e.target.files?.[0] && handleUpload(e.target.files[0])} />
          <button
            onClick={() => fileRef.current?.click()}
            disabled={loading}
            style={{
              padding: "12px 32px", fontSize: 14, fontWeight: 700, textTransform: "uppercase",
              border: "2px solid #383838", background: "#6FC2FF", color: "#383838", cursor: "pointer",
              boxShadow: "4px 4px 0px #383838", transition: "all 0.15s",
            }}
            onMouseEnter={(e) => { e.currentTarget.style.boxShadow = "2px 2px 0px #383838"; e.currentTarget.style.transform = "translate(2px,2px)"; }}
            onMouseLeave={(e) => { e.currentTarget.style.boxShadow = "4px 4px 0px #383838"; e.currentTarget.style.transform = "translate(0,0)"; }}
          >
            {loading ? "分析中..." : "上传文件"}
          </button>
        </div>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 1000, margin: "0 auto", padding: "24px 16px", minHeight: "100vh" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24, background: "#FFD500", border: "2px solid #383838", padding: "12px 20px", boxShadow: "4px 4px 0px #383838" }}>
        <span style={{ fontWeight: 700, fontSize: 16, textTransform: "uppercase", letterSpacing: "0.05em" }}>智能分析工作台</span>
        <button
          onClick={() => setSpec(null)}
          style={{ padding: "6px 16px", fontWeight: 700, fontSize: 13, border: "2px solid #383838", background: "#fff", cursor: "pointer", textTransform: "uppercase" }}
        >
          重新上传
        </button>
      </div>
      <Renderer spec={spec} registry={registry} />
    </div>
  );
}

export default App;
