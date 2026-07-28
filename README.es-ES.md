# NoChatbot Data Analyze Helper

**[English](./README.md) | [中文](./README_CN.md)**

> Sube cualquier conjunto de datos o conecta una base de datos. La IA lo analiza y construye un tablero interactivo en tiempo real. Sin chatbots. Sin conversaciones. Solo resultados.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![json-render](https://img.shields.io/badge/json--render-0.8-000000?logo=vercel&logoColor=white)](https://json-render.vercel.app/)
[![Recharts](https://img.shields.io/badge/Recharts-3.7-FF6384)](https://recharts.org/)

## Capturas de Pantalla

| Frontend | Consultas Recomendadas |
|----------|-------------------|
| ![Frontend](resource/fronted%20(1).png) | ![Recommend](resource/recommendAnalyze.png) |

| Gráfico de Barras | Gráfico de Líneas | Gráfico de Pastel |
|-----------|------------|-----------|
| ![Bar](resource/zhuxing.png) | ![Line](resource/zhexian.png) | ![Pie](resource/bingzhuang.png) |

> Las capturas de pantalla anteriores muestran algunos ejemplos. El sistema también genera barras de progreso, tarjetas de comparación de KPI, tarjetas de estadísticas con sparklines, tablas de datos, tarjetas de alerta y más; todo elegido automáticamente según tus datos.

## Qué Hace

La mayoría de las herramientas de análisis de datos requieren que describas lo que quieres en una interfaz de chat. Este proyecto adopta un enfoque diferente:

**Modo 1 — Carga de Archivos:**
1. Sube un archivo (CSV, Excel, JSON o TSV)
2. La IA detecta automáticamente los tipos de columna, calcula estadísticas, encuentra correlaciones y recomienda visualizaciones
3. Se genera un tablero único al instante

**Modo 2 — Consulta de Base de Datos:**
1. Conéctate a una base de datos MySQL y escanea el esquema
2. La IA genera consultas analíticas recomendadas basadas en tus datos
3. Haz preguntas en lenguaje natural — se convierten a SQL automáticamente
4. O escribe SQL directamente — los resultados se visualizan de la misma manera

Sin prompts. Sin idas y vueltas. Una acción, un tablero.

## Características

- **Flujo de trabajo sin conversación** — arrastra y suelta un archivo o haz una pregunta, obtén un tablero completo
- **Detección inteligente de datos** — identifica automáticamente series temporales, categorías, porcentajes y correlaciones
- **Generación de UI dinámica** — la IA genera un diseño único para cada conjunto de datos usando [json-render](https://json-render.vercel.app/)
- **Visualizaciones ricas** — gráficos de líneas, barras, pasteles, barras de progreso, tarjetas de KPI con sparklines
- **Insights impulsados por IA** — cada gráfico incluye un resumen que destaca las conclusiones clave
- **Integración de base de datos** — conecta MySQL, escanea el esquema, obtén consultas recomendadas por IA
- **Consultas en lenguaje natural** — haz preguntas en lenguaje sencillo, obtén SQL + visualizaciones
- **Análisis profundo** — sandbox e2b opcional para investigaciones avanzadas de varios pasos
- **Soporte multi-formato** — CSV, TSV, JSON, XLSX/XLS
- **Bilingüe** — maneja datos en inglés y chino de forma nativa
- **Fallback elegante** — si el LLM no está disponible, un motor de plantillas genera el tablero en su lugar
- **Caché de recomendaciones** — las consultas recomendadas se almacenan en caché al iniciar el servidor (TTL configurable)

## Arquitectura

```
┌──────────────┐                        ┌──────────────────────────────┐
│   Frontend   │  POST /analyze         │          Backend             │
│  React 19    │ ────────────────────▶  │                              │
│  + Vite      │                        │  analyzer.py  → stats        │
│  + Recharts  │  POST /db/query        │  llm.py       → AI spec     │
│  + json-render ────────────────────▶  │  nl2sql.py    → NL to SQL   │
│              │                        │  db.py        → MySQL        │
│              │  JSON spec             │  e2b_runner.py→ deep analysis│
│              │ ◀────────────────────  │  spec_generator.py (fallback)│
└──────────────┘                        └──────────────────────────────┘
```

## Inicio Rápido

### Backend

```bash
cd backend
pip install -r requirements.txt
```

Crea un archivo `.env`:

```env
LLM_API_KEY=your-api-key
LLM_BASE_URL=your-base-url
LLM_MODEL=claude-opus-4-6-thinking   # opcional

# Base de datos (opcional, para modo DB)
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your-password
DB_NAME=your-database

# Caché
REC_CACHE_TTL=3600   # TTL de la caché de recomendaciones en segundos, defecto 1h
```

```bash
uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Abre `http://localhost:5173`.

## Endpoints de la API

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/analyze` | Subir archivo → análisis → especificación del tablero |
| POST | `/db/scan` | Escanear esquema de base de datos MySQL |
| GET | `/db/recommend` | Obtener consultas recomendadas por IA (en caché) |
| POST | `/db/query` | Lenguaje natural → SQL → especificación del tablero |
| POST | `/db/query-sql` | SQL directo → especificación del tablero |
| POST | `/analyze/deep` | Análisis profundo vía sandbox e2b |

## Stack Tecnológico

| Capa | Tecnología | Propósito |
|-------|-----------|---------|
| Backend | [Python](https://www.python.org/) + [FastAPI](https://fastapi.tiangolo.com/) | Servidor API y análisis de datos |
| Datos | [Pandas](https://pandas.pydata.org/) | Parsing, estadísticas, correlación |
| Base de Datos | [PyMySQL](https://pymysql.readthedocs.io/) | Conexión y consultas MySQL |
| IA | API compatible con OpenAI | Generación de especificaciones, NL2SQL, recomendaciones |
| Frontend | [React 19](https://react.dev/) + [TypeScript](https://www.typescriptlang.org/) | Renderizado de UI |
| Motor de UI | [json-render](https://json-render.vercel.app/) | Renderizado dinámico de componentes desde especificaciones JSON |
| Gráficos | [Recharts](https://recharts.org/) | Gráficos de líneas, barras, pasteles y sparklines |
| Validación | [Zod](https://zod.dev/) | Validación de esquema de props de componentes |

## Licencia

MIT
