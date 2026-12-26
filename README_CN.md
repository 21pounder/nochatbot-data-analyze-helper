# NoChatbot 数据分析助手

[English](./README.md) · **中文**

上传一组表格和文档，提出一个问题，或留空生成概览。报告展示计算步骤、图表和结论引用，点击引用可以查看原始资料或中间结果。也可以连接 MySQL，用自然语言或 SQL 查询数据。

![文件分析报告与证据](./resource/agent-analysis-report.png)

## 试一份报告

启动[本地服务](#快速开始)后，打开 [http://localhost:5173](http://localhost:5173)，选择「文件分析」→「选择文件」，上传 [sales_data.csv](./sample_data/sales_data.csv)。输入以下问题，点击「生成报告」。

> 按 Sales 从高到低列出前三个月，显示各月的 Profit，并用柱状图展示。说明排名依据。

在「Agent 分析过程」查看工具调用记录。点击结论旁的 `A1` 等编号，可查看计算表、输入来源和行数，再对照原表的 `Month`、`Sales`、`Profit`。编号按本次请求的执行顺序分配，实际步骤由模型选择。

## 快速开始

下面的 Windows PowerShell 示例使用 uv、Python 3.14、Node.js 24 和 npm。两个终端都从仓库根目录开始。

### 后端

文件分析可以独立运行。下面的命令跳过仅用于数据库记忆的 `memu-py`，显式安装模型客户端和环境变量加载器，避免可选依赖的 Python 版本约束影响安装。

```powershell
cd backend
uv venv --python 3.14 .venv
.\.venv\Scripts\Activate.ps1
Get-Content requirements.txt | Where-Object { $_ -notmatch '^memu-py' } | uv pip install -r - openai python-dotenv
```

在 `backend/.env` 将以下占位值替换为支持 OpenAI Chat Completions 和工具调用的服务配置。启动时会初始化客户端，需要设置 `LLM_API_KEY`。仅体验基础统计时，可将它设为 `local-demo`，使用下方的 `mode=template` 示例。

```dotenv
LLM_API_KEY=your-api-key
LLM_BASE_URL=https://example.com/v1
LLM_MODEL=your-tool-calling-model
```

```powershell
python -m uvicorn main:app --reload --port 8000
```

打开 [API 文档](http://localhost:8000/docs)。服务启动时会尝试预热 MySQL 推荐查询缓存。仅使用文件分析时，可忽略数据库连接失败的预热日志。

### 前端

```powershell
cd frontend
npm install
npm run dev
```

### 只看基础统计

在仓库根目录运行以下命令。此请求跳过 Agent 和 AI 综合解读。返回的 `sources` 包含原表信息，`spec` 描述统计图表。网页默认使用 `mode=ai`。

```powershell
curl.exe -F "files=@sample_data/sales_data.csv" "http://localhost:8000/analyze/files?mode=template"
```

## 多文件分析流程

可以拖入多个文件，或选择文件夹后勾选需要的资料。浏览器为每个选中的文件提交一个 `files` 表单字段，另附可选的 `question`，最多 1,000 字。

| 输入 | 处理范围 |
| --- | --- |
| 每次提交 | 1–12 个文件，单个最多 32 MiB，合计最多 64 MiB |
| CSV、TSV、JSON、XLS、XLSX | 分表统计。每个工作簿读取前 8 张工作表 |
| TXT、Markdown、文本型 PDF | 按问题选取最多 4 段节选，每段最多 700 字。PDF 只提取前 80 页的文字，扫描件需先做 OCR |

```mermaid
flowchart TD
    upload["选择文件或文件夹"] --> parse["逐个解析，给有效来源分配 S1、S2…"]
    parse -->|没有可用来源| invalid["HTTP 422"]
    parse -->|AI 模式| agent["模型根据问题和来源选择工具"]
    agent -->|有剩余预算| tools["检查、筛选、聚合、关联、相关性或沙箱计算"]
    tools -->|结果编号 A1、A2… 或错误信息| agent
    agent -->|提交报告| check["校验引用并构建图表"]
    check --> render["前端渲染结论、证据和图表"]
    parse -->|基础模式| stats["各表统计和文档节选"]
    stats --> render
```

| 节点 | 输入、输出与约束 |
| --- | --- |
| [解析与统计](./backend/bundle_analysis.py) | `analyze_bundle` 调用 `inspect_file`，为每张有效表或文档分配来源 ID。表格保留完整数据供后续计算，文档提供带页码或行号的节选。 |
| [工具执行](./backend/analysis_agent.py) | `analyze_with_agent` 最多进行 6 轮常规分析、12 次分析工具调用。工具可检查数据、筛选、分组、计算相关性、按指定字段关联表格，或在 E2B 中运行 Python。关联时校验连接键和声明的基数关系。 |
| [结果复用](./backend/analysis_agent.py) | 计算表获得 `A` 编号，可继续作为工具输入。每张结果表最多 25 万行、100 列。计算表预览和 Agent 图表最多显示前 30 行，做排名时应先排序。 |
| [报告生成](./backend/analysis_agent.py) | 模型通过 `finish_analysis` 提交结论、限制和图表选择。后端仅保留引用已有来源 ID 的结论，用实际计算表生成图表。引用检查只验证 ID 存在，结论是否成立仍需对照证据。 |
| [前端渲染](./frontend/src/components/FileWorkspace.tsx) | `analysis_steps` 展示工具目的、结果或错误。`findings` 链接到 `sources`。`Renderer` 根据 `spec` 和[组件注册表](./frontend/src/components/registry.tsx)绘制仪表盘。 |

### 节点失败与降级

| 场景 | 处理方式 |
| --- | --- |
| 一份文件解析失败 | 记录到 `failures`，继续处理其他资料。没有可用来源、文件数量超限或总量超限时返回 422。 |
| 工具参数错误或关联关系不成立 | 将错误写入 `analysis_steps` 并回传模型，允许在预算内调整参数。达到上限后要求模型提交报告。 |
| 模型超时或限流 | Agent 与备用解读的客户端超时均设为 45 秒，SDK 自动重试次数为 0。保留已完成的计算。仅当有效结论和衍生结果都为空时，尝试基于前 18 个来源生成备用解读。若再次失败，报告会标明解读不可用。 |
| 缺少有效图表 | 用每张原表的统计生成基础图表。纯文档报告可以只有节选和文字。查看 `limitations` 和 `failures` 确认覆盖范围。 |

例如，第四季度文件损坏时，前三季度仍可出图。当前服务会列出失败文件，全年营收是否完整还需结合来源核对。分析在单次 HTTP 请求内执行，重复提交会重新计算，进程重启后需要重新上传。

## 数据流向与可选服务

AI 模式会将问题、表结构、文档节选和工具返回的样本等发给模型服务。

- **E2B** 在 `backend/.env` 设置 `E2B_API_KEY`，供 `run_python` 和深度分析使用。文件 Agent 会把选中的输入表上传到远程沙箱，禁用沙箱联网，单次代码执行限时 25 秒。
- **MySQL** 在 `backend/.env` 配置 `DB_HOST`、`DB_PORT`、`DB_USER`、`DB_PASSWORD` 和 `DB_NAME`。推荐问题在进程内缓存，`REC_CACHE_TTL` 默认 3,600 秒。文件分析无需 MySQL。
- **memU** 手动扫描数据库时，后端尝试通过可选的 `memu-py` 记忆表结构。当前[推荐和自然语言转 SQL](./backend/nl2sql.py)从 `get_meta()` 读取 Schema。文件分析的来源和计算结果只在当前请求内复用。

## API

| 方法与路径 | 用途 |
| --- | --- |
| `POST /analyze/files` | 文件工作区入口。用 multipart 提交一个或多个 `files` 和可选的 `question`，查询参数 `mode` 默认为 `ai`。返回来源、步骤、结论、限制、失败项和图表规格。 |
| `POST /analyze` | 单表接口，用 `file` 上传一个表格，返回 `analysis` 和 `spec`。 |
| `POST /analyze/deep` | 提交 `data_csv` 和 `question`，在 E2B 中执行深度分析。 |
| `POST /db/scan` · `GET /db/recommend` | 扫描 MySQL 表结构、获取推荐问题。 |
| `POST /db/query` · `POST /db/query-sql` | 分别提交 `question` 或 `sql`，返回 SQL、统计和仪表盘规格。 |

## 界面示例

| 首页 | 推荐查询 |
| --- | --- |
| ![首页](./resource/fronted%20%281%29.png) | ![推荐查询](./resource/recommendAnalyze.png) |

| 柱状图 | 折线图 | 饼图 |
| --- | --- | --- |
| ![柱状图](./resource/zhuxing.png) | ![折线图](./resource/zhexian.png) | ![饼图](./resource/bingzhuang.png) |

## 许可证

MIT
