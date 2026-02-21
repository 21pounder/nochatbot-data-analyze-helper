# NoChatbot 智能数据分析工作台

**[English](./README.md) | [中文](./README_CN.md)**

> 上传任意数据集，AI 自动分析并实时生成交互式仪表盘。无需对话，无需等待，直接出结果。

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![json-render](https://img.shields.io/badge/json--render-0.8-000000?logo=vercel&logoColor=white)](https://json-render.vercel.app/)
[![Recharts](https://img.shields.io/badge/Recharts-3.7-FF6384)](https://recharts.org/)

## 演示

https://github.com/user-attachments/assets/20260221-0933-02.3536006.mp4

<video src="resource/20260221-0933-02.3536006.mp4" controls width="100%"></video>

## 这是什么

大多数数据分析工具需要你在聊天界面里描述需求，然后等 AI 回复。这个项目完全不同：

1. **上传**一个文件（CSV、Excel、JSON 或 TSV）
2. **AI 自动**识别列类型、计算统计指标、发现相关性、推荐可视化方案
3. **实时生成**一个独一无二的交互式仪表盘 — 每次分析都会产生不同的 UI

不需要提示词，不需要来回对话。一次上传，一个仪表盘。

## 功能特性

- **零对话工作流** — 拖拽文件即可获得完整仪表盘
- **智能数据识别** — 自动检测时间序列、分类数据、百分比和相关性
- **动态 UI 生成** — AI 使用 [json-render](https://json-render.vercel.app/) 为每个数据集生成独特布局
- **丰富的可视化** — 折线图、柱状图、饼图、进度条、带迷你图的 KPI 卡片
- **AI 洞察总结** — 每个图表附带一句话总结，点明关键发现
- **多格式支持** — CSV、TSV、JSON、XLSX/XLS
- **中英双语** — 原生支持中文和英文数据
- **优雅降级** — LLM 不可用时，模板引擎自动接管生成仪表盘

## 架构

```
┌──────────────┐     POST /analyze     ┌──────────────────────────┐
│   前端        │ ──────────────────▶   │         后端              │
│  React 19    │                       │                          │
│  + Vite      │     JSON spec         │  analyzer.py  → 统计分析  │
│  + Recharts  │ ◀──────────────────   │  llm.py       → AI 生成  │
│  + json-render                       │  spec_generator.py       │
└──────────────┘                       │       (模板降级)          │
                                       └──────────────────────────┘
```

**数据流：** 文件上传 → `analyzer.py` 解析并计算统计指标 → `llm.py` 将分析结果发送给 LLM 生成 UI 规格（含图表总结） → 前端将规格渲染为交互式仪表盘。

## 快速开始

### 后端

```bash
cd backend
pip install -r requirements.txt
```

创建 `.env` 文件：

```env
LLM_API_KEY=your-api-key
LLM_BASE_URL=your-base-url
LLM_MODEL=claude-opus-4-6-thinking  # 可选
```

```bash
uvicorn main:app --reload --port 8000
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

打开 `http://localhost:5173`，从 `sample_data/` 上传一个文件，观看仪表盘实时生成。

## 示例数据

`sample_data/` 目录包含 60+ 个跨领域数据集：

| 领域 | 示例 |
|------|------|
| 销售与营收 | sales_data.csv, quarterly_revenue.xlsx |
| 物联网与传感器 | iot_sensor_data.csv, smart_home.json |
| 电商 | e_commerce_orders.csv |
| 金融 | stock_prices.csv |
| 教育 | 教育分析数据.csv |
| 房产 | 房产分析数据.csv |

## 技术栈

| 层级 | 技术 | 用途 |
|------|------|------|
| 后端 | [Python](https://www.python.org/) + [FastAPI](https://fastapi.tiangolo.com/) | API 服务与数据分析 |
| 数据 | [Pandas](https://pandas.pydata.org/) | 解析、统计、相关性计算 |
| AI | OpenAI 兼容 API | UI 规格生成与图表总结 |
| 前端 | [React 19](https://react.dev/) + [TypeScript](https://www.typescriptlang.org/) | UI 渲染 |
| UI 引擎 | [json-render](https://json-render.vercel.app/) | 从 JSON 规格动态渲染组件 |
| 图表 | [Recharts](https://recharts.org/) | 折线图、柱状图、饼图与迷你图 |
| 校验 | [Zod](https://zod.dev/) | 组件属性 Schema 校验 |

## 许可证

MIT
