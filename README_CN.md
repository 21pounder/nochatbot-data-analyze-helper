# NoChatbot 数据分析助手

**[English](./README.md) | [中文](./README_CN.md)**

> 上传数据集或连接数据库，AI 自动分析并实时生成交互式仪表盘。无需聊天，无需对话，直接出结果。

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![json-render](https://img.shields.io/badge/json--render-0.8-000000?logo=vercel&logoColor=white)](https://json-render.vercel.app/)
[![Recharts](https://img.shields.io/badge/Recharts-3.7-FF6384)](https://recharts.org/)

## 演示

### CSV 文件分析

https://github.com/user-attachments/assets/csvDemo.mp4

### 数据库查询

https://github.com/user-attachments/assets/databaseDemo.mp4

## 截图

| 前端界面 | 推荐查询 |
|---------|---------|
| ![前端](resource/fronted%20(1).png) | ![推荐](resource/recommendAnalyze.png) |

| 柱状图 | 饼状图 |
|--------|--------|
| ![柱状图](resource/zhuxing.png) | ![饼状图](resource/bingzhuang.png) |

## 功能介绍

大多数数据分析工具需要你在聊天界面中描述需求。本项目采用不同的方式：

**模式一 — 文件上传：**
1. 上传文件（CSV、Excel、JSON 或 TSV）
2. AI 自动检测列类型、计算统计数据、发现相关性、推荐可视化方案
3. 实时生成独一无二的仪表盘

**模式二 — 数据库查询：**
1. 连接 MySQL 数据库并扫描表结构
2. AI 根据数据自动生成推荐分析查询
3. 用自然语言提问 — 自动转换为 SQL 执行
4. 也可以直接写 SQL — 结果同样自动可视化

无需提示词，无需来回对话。一次操作，一个仪表盘。

## 特性

- **零对话工作流** — 拖拽文件或提出问题，即刻获得完整仪表盘
- **智能数据检测** — 自动识别时间序列、分类数据、百分比和相关性
- **动态 UI 生成** — AI 使用 [json-render](https://json-render.vercel.app/) 为每个数据集生成独特布局
- **丰富的可视化** — 折线图、柱状图、饼图、进度条、带迷你趋势图的 KPI 卡片
- **AI 洞察** — 每个图表附带关键发现摘要
- **数据库集成** — 连接 MySQL，扫描表结构，获取 AI 推荐查询
- **自然语言查询** — 用中文/英文提问，自动生成 SQL 并可视化
- **深度分析** — 可选的 e2b 沙箱环境进行多步骤深入研究
- **多格式支持** — CSV、TSV、JSON、XLSX/XLS
- **中英双语** — 原生支持中文和英文数据
- **优雅降级** — LLM 不可用时，模板引擎自动生成仪表盘
- **推荐缓存** — 服务启动时预热推荐查询缓存（TTL 可配置）

## 架构

```
┌──────────────┐                        ┌──────────────────────────────┐
│   前端        │  POST /analyze         │          后端                │
│  React 19    │ ────────────────────▶  │                              │
│  + Vite      │                        │  analyzer.py  → 统计分析      │
│  + Recharts  │  POST /db/query        │  llm.py       → AI 生成规格   │
│  + json-render ────────────────────▶  │  nl2sql.py    → 自然语言转SQL  │
│              │                        │  db.py        → MySQL 连接    │
│              │  JSON spec             │  e2b_runner.py→ 深度分析       │
│              │ ◀────────────────────  │  spec_generator.py (降级方案)  │
└──────────────┘                        └──────────────────────────────┘
```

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
LLM_MODEL=claude-opus-4-6-thinking   # 可选

# 数据库（可选，用于数据库模式）
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your-password
DB_NAME=your-database

# 缓存
REC_CACHE_TTL=3600   # 推荐查询缓存过期时间（秒），默认 1 小时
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

打开 `http://localhost:5173`。

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/analyze` | 上传文件 → 分析 → 仪表盘规格 |
| POST | `/db/scan` | 扫描 MySQL 数据库表结构 |
| GET | `/db/recommend` | 获取 AI 推荐查询（带缓存） |
| POST | `/db/query` | 自然语言 → SQL → 仪表盘规格 |
| POST | `/db/query-sql` | 直接 SQL → 仪表盘规格 |
| POST | `/analyze/deep` | 通过 e2b 沙箱进行深度分析 |

## 技术栈

| 层级 | 技术 | 用途 |
|------|------|------|
| 后端 | [Python](https://www.python.org/) + [FastAPI](https://fastapi.tiangolo.com/) | API 服务 & 数据分析 |
| 数据处理 | [Pandas](https://pandas.pydata.org/) | 解析、统计、相关性分析 |
| 数据库 | [PyMySQL](https://pymysql.readthedocs.io/) | MySQL 连接 & 查询 |
| AI | OpenAI 兼容 API | 规格生成、自然语言转 SQL、推荐查询 |
| 前端 | [React 19](https://react.dev/) + [TypeScript](https://www.typescriptlang.org/) | UI 渲染 |
| UI 引擎 | [json-render](https://json-render.vercel.app/) | 从 JSON 规格动态渲染组件 |
| 图表 | [Recharts](https://recharts.org/) | 折线图、柱状图、饼图 & 迷你趋势图 |
| 校验 | [Zod](https://zod.dev/) | 组件属性 Schema 校验 |

## 许可证

MIT
