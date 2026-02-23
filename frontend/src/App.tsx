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

const API = "http://localhost:8000";

const cardStyle = (bg: string) => ({
  flex: 1, background: bg, border: "2px solid #383838", padding: "32px 24px",
  boxShadow: "5px 5px 0px #383838", cursor: "pointer", transition: "all 0.15s", textAlign: "center" as const,
});

function App() {
  const [mode, setMode] = useState<"home" | "db" | "dashboard">("home");
  const [spec, setSpec] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [phase, setPhase] = useState("");
  const [recs, setRecs] = useState<any[]>([]);
  const [question, setQuestion] = useState("");
  const [recsLoading, setRecsLoading] = useState(false);
  const [dataCsv, setDataCsv] = useState("");
  const [deepOpen, setDeepOpen] = useState(false);
  const [deepQ, setDeepQ] = useState("");
  const [deepLoading, setDeepLoading] = useState(false);
  const [deepResults, setDeepResults] = useState<any[]>([]);
  const fileRef = useRef<HTMLInputElement>(null);

  async function handleUpload(file: File) {
    setLoading(true);
    setPhase("正在解析数据...");
    const form = new FormData();
    form.append("file", file);
    try {
      await new Promise((r) => setTimeout(r, 600));
      setPhase("AI 正在分析...");
      const res = await fetch(`${API}/analyze`, { method: "POST", body: form });
      const data = await res.json();
      setPhase("正在构建 UI...");
      await new Promise((r) => setTimeout(r, 500));
      setSpec(data.spec);
      if (data.analysis?.sample_rows) setDataCsv(JSON.stringify(data.analysis.sample_rows));
      setMode("dashboard");
    } catch {
      alert("分析失败，请确认后端已启动");
    }
    setLoading(false);
    setPhase("");
  }

  function enterDbMode() {
    setMode("db");
    setRecsLoading(true);
    fetch(`${API}/db/recommend`).then(r => r.json()).then(d => setRecs(d.recommendations || []))
      .catch(() => setRecs([])).finally(() => setRecsLoading(false));
  }

  async function handleDbQuery(q: string) {
    setLoading(true);
    setPhase("AI 正在生成查询...");
    try {
      const res = await fetch(`${API}/db/query`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q }),
      });
      const data = await res.json();
      if (data.error) { alert(data.error); }
      else {
        setPhase("正在构建 UI...");
        await new Promise((r) => setTimeout(r, 500));
        setSpec(data.spec);
        if (data.analysis?.sample_rows) setDataCsv(JSON.stringify(data.analysis.sample_rows));
        setMode("dashboard");
      }
    } catch {
      alert("查询失败，请确认后端和数据库已启动");
    }
    setLoading(false);
    setPhase("");
  }

  async function handleDbSql(sql: string) {
    setLoading(true);
    setPhase("正在执行查询...");
    try {
      const res = await fetch(`${API}/db/query-sql`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sql }),
      });
      const data = await res.json();
      setPhase("正在构建 UI...");
      await new Promise((r) => setTimeout(r, 500));
      setSpec(data.spec);
      if (data.analysis?.sample_rows) setDataCsv(JSON.stringify(data.analysis.sample_rows));
      setMode("dashboard");
    } catch {
      alert("查询失败");
    }
    setLoading(false);
    setPhase("");
  }

  async function handleDeep() {
    if (!deepQ.trim() || deepLoading) return;
    setDeepLoading(true);
    try {
      const res = await fetch(`${API}/analyze/deep`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ data_csv: dataCsv, question: deepQ }),
      });
      const data = await res.json();
      setDeepResults((prev) => [...prev, { question: deepQ, ...data }]);
      setDeepQ("");
    } catch {
      alert("深度分析失败");
    }
    setDeepLoading(false);
  }

  if (mode === "home") {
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
            上传数据或连接数据库，AI 自动分析并<strong>实时生成</strong>交互式仪表盘。
          </p>

          {/* Two entry cards */}
          <input ref={fileRef} type="file" accept=".csv,.xlsx,.xls,.json,.tsv" hidden onChange={(e) => e.target.files?.[0] && handleUpload(e.target.files[0])} />
          <div style={{ display: "flex", gap: 20, maxWidth: 600, margin: "0 auto" }}>
            <div
              style={cardStyle("#6FC2FF")}
              onClick={() => !loading && fileRef.current?.click()}
              onMouseEnter={(e) => { e.currentTarget.style.boxShadow = "2px 2px 0px #383838"; e.currentTarget.style.transform = "translate(3px,3px)"; }}
              onMouseLeave={(e) => { e.currentTarget.style.boxShadow = "5px 5px 0px #383838"; e.currentTarget.style.transform = "translate(0,0)"; }}
            >
              <div style={{ fontSize: 32, marginBottom: 10 }}>📁</div>
              <div style={{ fontWeight: 700, fontSize: 15, textTransform: "uppercase" }}>
                {loading ? phase : "上传文件分析"}
              </div>
              <div style={{ color: "#383838", fontSize: 13, marginTop: 6 }}>CSV、Excel、JSON、TSV</div>
            </div>
            <div
              style={cardStyle("#4DD4D0")}
              onClick={() => !loading && enterDbMode()}
              onMouseEnter={(e) => { e.currentTarget.style.boxShadow = "2px 2px 0px #383838"; e.currentTarget.style.transform = "translate(3px,3px)"; }}
              onMouseLeave={(e) => { e.currentTarget.style.boxShadow = "5px 5px 0px #383838"; e.currentTarget.style.transform = "translate(0,0)"; }}
            >
              <div style={{ fontSize: 32, marginBottom: 10 }}>🗄️</div>
              <div style={{ fontWeight: 700, fontSize: 15, textTransform: "uppercase" }}>数据库查询分析</div>
              <div style={{ color: "#383838", fontSize: 13, marginTop: 6 }}>自然语言查询 MySQL</div>
            </div>
          </div>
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

  if (mode === "db") {
    return (
      <div style={{ minHeight: "100vh", background: "#F4EFEA", padding: "0 16px" }}>
        <div style={{ maxWidth: 900, margin: "0 auto", paddingTop: 40 }}>
          <button onClick={() => setMode("home")} style={{ padding: "6px 16px", fontWeight: 700, fontSize: 13, border: "2px solid #383838", background: "#fff", cursor: "pointer", textTransform: "uppercase", marginBottom: 24 }}>
            返回首页
          </button>

          <h2 style={{ fontSize: 28, fontWeight: 700, marginBottom: 24 }}>数据库查询分析</h2>

          {/* NL input */}
          <div style={{ background: "#fff", border: "2px solid #383838", padding: 20, boxShadow: "4px 4px 0px #383838", marginBottom: 24 }}>
            <div style={{ fontWeight: 700, fontSize: 12, textTransform: "uppercase", letterSpacing: "0.08em", marginBottom: 12 }}>自然语言查询</div>
            <div style={{ display: "flex", gap: 10 }}>
              <input
                value={question} onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && question.trim() && !loading && handleDbQuery(question)}
                placeholder="例：最近三个月销量前10的产品是什么？"
                style={{ flex: 1, padding: "10px 14px", fontSize: 14, border: "2px solid #383838", outline: "none" }}
              />
              <button
                onClick={() => question.trim() && !loading && handleDbQuery(question)}
                disabled={loading || !question.trim()}
                style={{ padding: "10px 24px", fontWeight: 700, fontSize: 13, border: "2px solid #383838", background: "#6FC2FF", cursor: "pointer", textTransform: "uppercase" }}
              >
                {loading ? phase : "查询"}
              </button>
            </div>
          </div>

          {/* Recommendations */}
          <div style={{ fontWeight: 700, fontSize: 12, textTransform: "uppercase", letterSpacing: "0.08em", marginBottom: 12 }}>推荐查询</div>
          {recsLoading ? (
            <div style={{ color: "#666", fontSize: 14 }}>AI 正在生成推荐查询...</div>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              {recs.map((r, i) => (
                <div
                  key={i}
                  onClick={() => !loading && handleDbSql(r.sql)}
                  style={{ background: "#fff", border: "2px solid #383838", padding: "16px 20px", boxShadow: "4px 4px 0px #383838", cursor: "pointer", transition: "all 0.15s" }}
                  onMouseEnter={(e) => { e.currentTarget.style.boxShadow = "2px 2px 0px #383838"; e.currentTarget.style.transform = "translate(2px,2px)"; }}
                  onMouseLeave={(e) => { e.currentTarget.style.boxShadow = "4px 4px 0px #383838"; e.currentTarget.style.transform = "translate(0,0)"; }}
                >
                  <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 4 }}>{r.title}</div>
                  <div style={{ color: "#666", fontSize: 13 }}>{r.description}</div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    );
  }

  return (
    <div style={{ maxWidth: 1000, margin: "0 auto", padding: "24px 16px", minHeight: "100vh" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24, background: "#FFD500", border: "2px solid #383838", padding: "12px 20px", boxShadow: "4px 4px 0px #383838" }}>
        <span style={{ fontWeight: 700, fontSize: 16, textTransform: "uppercase", letterSpacing: "0.05em" }}>智能分析工作台</span>
        <button
          onClick={() => { setSpec(null); setMode("home"); }}
          style={{ padding: "6px 16px", fontWeight: 700, fontSize: 13, border: "2px solid #383838", background: "#fff", cursor: "pointer", textTransform: "uppercase" }}
        >
          返回首页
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

      {/* Deep Analysis - collapsible */}
      <div style={{ marginTop: 24, border: "2px solid #383838", background: "#fff", boxShadow: "4px 4px 0px #383838" }}>
        <div
          onClick={() => setDeepOpen(!deepOpen)}
          style={{ padding: "12px 20px", cursor: "pointer", display: "flex", justifyContent: "space-between", alignItems: "center", background: deepOpen ? "#4DD4D0" : "#fff" }}
        >
          <span style={{ fontWeight: 700, fontSize: 14, textTransform: "uppercase" }}>深度分析</span>
          <span style={{ fontSize: 12, color: "#666" }}>{deepOpen ? "收起 ▲" : "展开 ▼"}</span>
        </div>

        {deepOpen && (
          <div style={{ padding: 20 }}>
            <div style={{ display: "flex", gap: 10, marginBottom: 16 }}>
              <input
                value={deepQ} onChange={(e) => setDeepQ(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleDeep()}
                placeholder="例：对这份数据做趋势预测..."
                style={{ flex: 1, padding: "10px 14px", fontSize: 14, border: "2px solid #383838", outline: "none" }}
              />
              <button
                onClick={handleDeep} disabled={deepLoading || !deepQ.trim()}
                style={{ padding: "10px 24px", fontWeight: 700, fontSize: 13, border: "2px solid #383838", background: "#6FC2FF", cursor: "pointer", textTransform: "uppercase" }}
              >
                {deepLoading ? "分析中..." : "分析"}
              </button>
            </div>

            {deepResults.map((r, i) => (
              <div key={i} style={{ border: "2px solid #383838", padding: 16, marginBottom: 12, background: "#FAFAFA" }}>
                <div style={{ fontWeight: 700, fontSize: 14, marginBottom: 12 }}>{r.question}</div>
                {r.steps?.map((s: any, j: number) => (
                  <div key={j} style={{ marginBottom: 12, paddingLeft: 12, borderLeft: s.done ? "3px solid #4DD4D0" : "3px solid #6FC2FF" }}>
                    <div style={{ fontSize: 12, color: "#999", marginBottom: 4 }}>Step {s.step}</div>
                    <div style={{ fontSize: 13, marginBottom: 6 }}>{s.thought}</div>
                    {s.output && <pre style={{ fontSize: 12, whiteSpace: "pre-wrap", background: "#fff", padding: 8, marginBottom: 6 }}>{s.output}</pre>}
                    {s.error && <div style={{ color: "#FF6B6B", fontSize: 12, marginBottom: 6 }}>{s.error}</div>}
                    {s.charts?.map((c: string, k: number) => (
                      <img key={k} src={`data:image/png;base64,${c}`} style={{ maxWidth: "100%", border: "1px solid #ddd", marginBottom: 6 }} />
                    ))}
                    {s.code && (
                      <details style={{ fontSize: 11, color: "#666" }}>
                        <summary style={{ cursor: "pointer" }}>查看代码</summary>
                        <pre style={{ marginTop: 4, whiteSpace: "pre-wrap" }}>{s.code}</pre>
                      </details>
                    )}
                  </div>
                ))}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;
