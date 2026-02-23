from fastapi import FastAPI, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from analyzer import analyze
from db import async_scan_schema, execute_query
from e2b_runner import deep_analyze
from llm import generate_spec_with_llm
from nl2sql import generate_recommendations, nl_to_sql
from spec_generator import generate_spec

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.on_event("startup")
async def _warm_recommend_cache():
    try:
        from db import scan_schema
        scan_schema()
        generate_recommendations()
        print("[startup] Recommendation cache warmed")
    except Exception as e:
        print(f"[startup] Cache warm failed (non-fatal): {e}")


class QueryRequest(BaseModel):
    question: str


class SqlRequest(BaseModel):
    sql: str


class DeepRequest(BaseModel):
    data_csv: str
    question: str


@app.post("/analyze")
async def analyze_file(file: UploadFile, mode: str = Query("ai")):
    data = await file.read()
    analysis = analyze(data, file.filename)
    if mode == "ai":
        try:
            spec = generate_spec_with_llm(analysis)
        except Exception as e:
            print(f"LLM failed, falling back to template: {e}")
            spec = generate_spec(analysis)
    else:
        spec = generate_spec(analysis)
    return {"spec": spec, "analysis": analysis}


@app.post("/db/scan")
async def db_scan():
    meta = await async_scan_schema()
    return {"ok": True, "tables": len(meta["tables"])}


@app.get("/db/recommend")
async def db_recommend():
    recs = generate_recommendations()
    return {"recommendations": recs}


@app.post("/db/query")
async def db_query(req: QueryRequest):
    try:
        sql = nl_to_sql(req.question)
    except ValueError as e:
        return {
            "error": (
                "Cannot convert this question to executable SQL. "
                "Ask a more concrete data query.\n"
                f"Reason: {e}"
            )
        }

    print(f"[NL2SQL] question: {req.question}")
    print(f"[NL2SQL] generated sql: {repr(sql)}")
    try:
        df = execute_query(sql)
    except Exception as e:
        return {"error": f"SQL execution failed: {e}"}

    data = df.to_csv(index=False).encode("utf-8")
    analysis = analyze(data, "query_result.csv")
    try:
        spec = generate_spec_with_llm(analysis)
    except Exception as e:
        print(f"LLM failed, falling back to template: {e}")
        spec = generate_spec(analysis)
    return {"spec": spec, "analysis": analysis, "sql": sql}


@app.post("/db/query-sql")
async def db_query_sql(req: SqlRequest):
    try:
        df = execute_query(req.sql)
    except Exception as e:
        return {"error": f"SQL execution failed: {e}"}

    data = df.to_csv(index=False).encode("utf-8")
    analysis = analyze(data, "query_result.csv")
    try:
        spec = generate_spec_with_llm(analysis)
    except Exception as e:
        print(f"LLM failed, falling back to template: {e}")
        spec = generate_spec(analysis)
    return {"spec": spec, "analysis": analysis, "sql": req.sql}


@app.post("/analyze/deep")
async def analyze_deep(req: DeepRequest):
    result = deep_analyze(req.data_csv, req.question)
    return result
