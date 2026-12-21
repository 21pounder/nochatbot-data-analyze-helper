import { useRef, useState } from "react";
import type { Spec } from "@json-render/core";
import { Renderer, StateProvider, VisibilityProvider, ActionProvider, ValidationProvider } from "@json-render/react";
import { registry } from "./registry";
import "./FileWorkspace.css";

type FileChoice = { key: string; path: string; file: File; selected: boolean };
type Source = { id: string; name: string; location: string; notes: string[]; row_count?: number;
  kind?: string; columns?: string[]; rows?: (string | number | boolean | null)[][];
  excerpts?: { location: string; text: string }[] };
type Report = {
  question: string; spec: Spec | null; sources: Source[];
  findings: { text: string; sources: string[] }[];
  failures: { name: string; location: string; error: string }[]; limitations: string[];
  analysis_steps?: { tool: string; purpose: string; result_id?: string; error?: string }[];
};
const TOOL_NAMES: Record<string, string> = {
  inspect_data: "检查数据", filter_data: "筛选数据", group_by: "分组聚合",
  correlation: "相关性分析", join_tables: "关联表格", run_python: "沙箱代码执行",
};
const EXTENSIONS = ".csv,.tsv,.xls,.xlsx,.json,.txt,.md,.pdf";
const supported = new Set(EXTENSIONS.split(","));
const MIB = 1024 * 1024;

export function FileWorkspace({ api, onBack }: { api: string; onBack: () => void }) {
  const filesInput = useRef<HTMLInputElement>(null);
  const [choices, setChoices] = useState<FileChoice[]>([]);
  const [question, setQuestion] = useState("");
  const [report, setReport] = useState<Report | null>(null);
  const [error, setError] = useState("");
  const [selectionNote, setSelectionNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [dragging, setDragging] = useState(false);
  const selected = choices.filter(choice => choice.selected);
  const bytes = selected.reduce((total, choice) => total + choice.file.size, 0);
  const limitMessage = selected.length > 12 ? "每次最多选择 12 个文件。" :
    bytes > 64 * MIB ? "所选文件总大小不能超过 64 MiB。" :
    selected.some(choice => choice.file.size > 32 * MIB) ? "请取消勾选超过 32 MiB 的文件。" : "";

  function addFiles(files: FileList | null) {
    const incoming = Array.from(files ?? []);
    const valid = incoming.filter(file => supported.has(`.${file.name.split(".").pop()?.toLowerCase()}`));
    setSelectionNote(incoming.length > valid.length ? `已跳过 ${incoming.length - valid.length} 个不支持的文件。` : "");
    setError("");
    setChoices(previous => {
      const next = new Map(previous.map(choice => [choice.key, choice]));
      for (const file of valid) {
        const path = file.webkitRelativePath || file.name;
        const key = JSON.stringify([path, file.size, file.lastModified]);
        if (!next.has(key)) next.set(key, { key, path, file, selected: true });
      }
      return Array.from(next.values());
    });
  }

  async function analyze() {
    if (busy || !selected.length || limitMessage) return;
    setBusy(true);
    setError("");
    const form = new FormData();
    for (const choice of selected) form.append("files", choice.file, choice.path);
    form.set("question", question);
    try {
      const response = await fetch(`${api}/analyze/files`, { method: "POST", body: form });
      const data = await response.json().catch(() => null);
      if (!response.ok || !data?.sources) {
        throw new Error(typeof data?.detail === "string" ? data.detail : `分析请求失败（HTTP ${response.status}）。`);
      }
      setReport(data);
      window.scrollTo(0, 0);
    } catch (failure) {
      setError(failure instanceof TypeError ? "无法连接后端分析服务。" :
        failure instanceof Error ? failure.message : "分析失败，请重试。");
    } finally {
      setBusy(false);
    }
  }

  return <main className="files-workspace">
    <header className="files-header">
      <button type="button" onClick={() => report ? setReport(null) : onBack()} disabled={busy}>
        ← {report ? "返回资料篮" : "返回首页"}
      </button>
      <div><h1>{report ? "文件分析报告" : "文件分析"}</h1>
        <p>{report ? report.question : "选择一批资料并提出问题，生成包含图表、解读和来源的报告。"}</p></div>
    </header>
    {report ? <>
      {report.findings.length > 0 && <section className="files-panel">
        <h2>AI 综合解读</h2>
        <ul className="files-findings">{report.findings.map((finding, i) => <li key={i}>
          {finding.text} {finding.sources.map(id => <a key={id} href={`#evidence-${id}`}>{id}</a>)}
        </li>)}</ul>
      </section>}
      {!!report.analysis_steps?.length && <section className="files-panel">
        <h2>Agent 分析过程</h2>
        <ol className="files-steps">{report.analysis_steps.map((step, index) => <li key={index}>
          <strong>{TOOL_NAMES[step.tool] ?? step.tool}</strong> · {step.purpose}
          {step.result_id && <a href={`#evidence-${step.result_id}`}> {step.result_id}</a>}
          {step.error && <p className="files-errors">{step.error}</p>}
        </li>)}</ol>
      </section>}
      <section className="files-panel">
        <h2>资料来源与证据</h2>
        {report.sources.map(source => <details id={`evidence-${source.id}`} key={source.id}
          open={source.excerpts ? true : undefined} className="files-evidence">
          <summary>{source.id} · {source.name} · {source.location}</summary>
          {source.row_count !== undefined && <p>{source.row_count.toLocaleString()} 行数据。</p>}
          {source.notes.map(note => <p key={note}>{note}</p>)}
          {source.rows && source.columns && <div className="files-result-table">
            <table><thead><tr>{source.columns.map(column => <th key={column}>{column}</th>)}</tr></thead>
              <tbody>{source.rows.map((row, index) => <tr key={index}>{row.map((value, column) =>
                <td key={column}>{value == null ? "—" : String(value)}</td>)}</tr>)}</tbody>
            </table>
            {source.row_count !== undefined && source.row_count > source.rows.length && <p>展示前 {source.rows.length} 行。</p>}
          </div>}
          {source.excerpts?.map(excerpt => <div className="files-excerpt" key={excerpt.location}>
            <strong>{excerpt.location}</strong><blockquote>{excerpt.text}</blockquote>
          </div>)}
        </details>)}
      </section>
      <section className="files-panel">
        <h2>分析范围</h2>
        <ul>{report.limitations.map((item, index) => <li key={index}>{item}</li>)}</ul>
        {report.failures.length > 0 && <ul className="files-errors">{report.failures.map((failure, index) =>
          <li key={index}>{failure.name} · {failure.location}：{failure.error}</li>)}</ul>}
      </section>
      {report.spec && <div className="files-charts"><StateProvider initialState={{}}><VisibilityProvider>
        <ActionProvider handlers={{}}><ValidationProvider customFunctions={{}}>
          <Renderer spec={report.spec} registry={registry} />
        </ValidationProvider></ActionProvider>
      </VisibilityProvider></StateProvider></div>}
    </> : <>
      <section className={`files-drop files-panel${dragging ? " is-dragging" : ""}`}
        onDragOver={event => { event.preventDefault(); if (!busy) setDragging(true); }}
        onDragLeave={event => { if (!event.currentTarget.contains(event.relatedTarget as Node | null)) setDragging(false); }}
        onDrop={event => { event.preventDefault(); setDragging(false); if (!busy) addFiles(event.dataTransfer.files); }}>
        <h2>将文件拖到这里</h2>
        <p>支持 CSV、TSV、Excel、JSON、TXT、Markdown 和文本型 PDF。</p>
        <div className="files-actions">
          <button type="button" onClick={() => filesInput.current?.click()} disabled={busy}>选择文件</button>
          <label className="folder-picker">选择文件夹
            <input aria-label="选择文件夹" type="file" ref={input => { input?.setAttribute("webkitdirectory", ""); }}
              disabled={busy} onChange={event => { addFiles(event.currentTarget.files); event.currentTarget.value = ""; }} />
          </label>
          <input aria-label="选择文件" ref={filesInput} type="file" accept={EXTENSIONS} multiple hidden
            onChange={event => { addFiles(event.currentTarget.files); event.currentTarget.value = ""; }} />
        </div>
      </section>
      {choices.length > 0 && <section className="files-panel">
        <div className="files-row"><h2>资料篮</h2><button type="button" disabled={busy} onClick={() => setChoices([])}>清空</button></div>
        <div className="files-list">
          {choices.map(choice => <label key={choice.key}>
            <input type="checkbox" checked={choice.selected} disabled={busy} onChange={event => {
              const checked = event.currentTarget.checked;
              setChoices(previous => previous.map(item => item.key === choice.key ? { ...item, selected: checked } : item));
            }} />
            <span>{choice.path}</span><small>{(choice.file.size / 1024).toLocaleString("zh-CN", { maximumFractionDigits: 1 })} KiB</small>
          </label>)}
        </div>
        <p>已选 {selected.length} / {choices.length} 个文件</p>
      </section>}
      <form className="files-panel" onSubmit={event => { event.preventDefault(); void analyze(); }}>
        <label htmlFor="files-question"><strong>你想了解什么？</strong></label>
        <textarea id="files-question" value={question} maxLength={1000} placeholder="例如：两份年度数据有什么变化？报告里的解释有哪些可以验证？"
          disabled={busy} onChange={event => setQuestion(event.currentTarget.value)} />
        <p>留空时生成资料概览。最多 12 个文件，单文件 32 MiB，总计 64 MiB。</p>
        {selectionNote && <p role="status">{selectionNote}</p>}
        {(error || limitMessage) && <p className="files-errors" role="alert">{error || limitMessage}</p>}
        {busy && <p role="status">正在解析文件、执行迭代分析并生成报告…</p>}
        <button className="files-primary" type="submit" disabled={busy || !selected.length || Boolean(limitMessage)}>生成报告</button>
      </form>
    </>}
  </main>;
}
