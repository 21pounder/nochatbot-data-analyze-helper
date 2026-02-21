import { useState, useRef } from "react";
import { Renderer, StateProvider, VisibilityProvider, ActionProvider, ValidationProvider } from "@json-render/react";
import { registry } from "./components/registry";
import "./App.css";

const FEATURES = [
  { icon: "📊", title: "智能分析", desc: "AI 自动识别数据特征，生成针对性分析" },
  { icon: "🧩", title: "动态 UI", desc: "每次分析生成独一无二的交互式仪表盘" },
  { icon: "⚡", title: "实时生成", desc: "观看 AI 逐步构建你的分析界面" },
];

const SAMPLES = [
  { name: "Sales & Revenue", color: "#4DD4D0" },
  { name: "IoT & Sensors", color: "#6FC2FF" },
  { name: "E-commerce", color: "#FF6B6B" },
  { name: "Stock Prices", color: "#FFD500" },
];

function App() {
  const [spec, setSpec] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [phase, setPhase] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);

  async function handleUpload(file: File) {
    setLoading(true);
    setPhase("正在解析数据...");
    const form = new FormData();
    form.append("file", file);
    try {
      await new Promise((r) => setTimeout(r, 600));
      setPhase("AI 正在分析...");
      const res = await fetch("http://localhost:8000/analyze", { method: "POST", body: form });
      const data = await res.json();
      setPhase("正在构建 UI...");
      await new Promise((r) => setTimeout(r, 500));
      setSpec(data.spec);
    } catch {
      alert("分析失败，请确认后端已启动");
    }
    setLoading(false);
    setPhase("");
  }

  if (!spec) {
    return (
      <div style={{ minHeight: "100vh", background: "#F4EFEA", padding: "0 16px" }}>
        {/* Hero */}
        <div style={{ maxWidth: 900, margin: "0 auto", paddingTop: 80, textAlign: "center" }}>
          <div style={{ display: "inline-block", background: "#FFD500", border: "2px solid #383838", padding: "4px 14px", fontSize: 11, fontWeight: 700, letterSpacing: "0.1em", textTransform: "uppercase", marginBottom: 20 }}>
            NO CHATBOT · DYNAMIC UI · AI AGENT
          </div>
          <h1 style={{ fontSize: 48, fontWeight: 700, letterSpacing: "-0.03em", lineHeight: 1.1, marginBottom: 12 }}>
            智能分析工作台
          </h1>
          <p style={{ color: "#666", fontSize: 18, maxWidth: 500, margin: "0 auto 36px" }}>
            上传任意数据，AI 自动分析并<strong>实时生成</strong>交互式仪表盘。无需对话，无需等待。
          </p>

          <input ref={fileRef} type="file" accept=".csv,.xlsx,.xls,.json,.tsv" hidden onChange={(e) => e.target.files?.[0] && handleUpload(e.target.files[0])} />
          <button
            onClick={() => fileRef.current?.click()}
            disabled={loading}
            style={{
              padding: "14px 40px", fontSize: 15, fontWeight: 700, textTransform: "uppercase",
              border: "2px solid #383838", background: "#6FC2FF", color: "#383838", cursor: "pointer",
              boxShadow: "5px 5px 0px #383838", transition: "all 0.15s",
            }}
            onMouseEnter={(e) => { e.currentTarget.style.boxShadow = "2px 2px 0px #383838"; e.currentTarget.style.transform = "translate(3px,3px)"; }}
            onMouseLeave={(e) => { e.currentTarget.style.boxShadow = "5px 5px 0px #383838"; e.currentTarget.style.transform = "translate(0,0)"; }}
          >
            {loading ? phase : "上传文件开始分析"}
          </button>
        </div>

        {/* Features */}
        <div style={{ maxWidth: 900, margin: "64px auto 0", display: "flex", gap: 16 }}>
          {FEATURES.map((f) => (
            <div key={f.title} style={{ flex: 1, background: "#fff", border: "2px solid #383838", padding: 20, boxShadow: "4px 4px 0px #383838" }}>
              <div style={{ fontSize: 28, marginBottom: 10 }}>{f.icon}</div>
              <div style={{ fontWeight: 700, fontSize: 15, marginBottom: 6, textTransform: "uppercase" }}>{f.title}</div>
              <div style={{ color: "#666", fontSize: 13, lineHeight: 1.5 }}>{f.desc}</div>
            </div>
          ))}
        </div>

        {/* Sample data hint */}
        <div style={{ maxWidth: 900, margin: "40px auto 0", background: "#fff", border: "2px solid #383838", padding: 20, boxShadow: "4px 4px 0px #383838" }}>
          <div style={{ fontWeight: 700, fontSize: 12, textTransform: "uppercase", letterSpacing: "0.08em", marginBottom: 12 }}>
            支持的数据场景
          </div>
          <div style={{ display: "flex", gap: 10 }}>
            {SAMPLES.map((s) => (
              <span key={s.name} style={{ background: s.color, border: "1.5px solid #383838", padding: "4px 12px", fontSize: 13, fontWeight: 600 }}>
                {s.name}
              </span>
            ))}
          </div>
          <div style={{ color: "#666", fontSize: 13, marginTop: 10 }}>
            上传 CSV、Excel、JSON 或 TSV，AI 自动识别列类型并生成分析
          </div>
        </div>

        {/* How it works */}
        <div style={{ maxWidth: 900, margin: "40px auto 80px", display: "flex", gap: 0 }}>
          {["上传数据", "AI 分析", "生成 UI"].map((step, i) => (
            <div key={step} style={{ flex: 1, background: i === 2 ? "#FFD500" : "#fff", border: "2px solid #383838", borderLeft: i > 0 ? "none" : undefined, padding: "16px 20px", textAlign: "center" }}>
              <div style={{ fontSize: 24, fontWeight: 700, color: "#6FC2FF" }}>{`0${i + 1}`}</div>
              <div style={{ fontWeight: 700, fontSize: 14, textTransform: "uppercase" }}>{step}</div>
            </div>
          ))}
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
      <StateProvider initialState={{}}>
        <VisibilityProvider>
          <ActionProvider handlers={{}}>
            <ValidationProvider customFunctions={{}}>
              <Renderer spec={spec} registry={registry} />
            </ValidationProvider>
          </ActionProvider>
        </VisibilityProvider>
      </StateProvider>
    </div>
  );
}

export default App;
