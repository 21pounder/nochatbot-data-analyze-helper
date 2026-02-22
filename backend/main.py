from fastapi import FastAPI, UploadFile, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from analyzer import analyze
from spec_generator import generate_spec
from llm import generate_spec_with_llm
from db import scan_schema, execute_query
from nl2sql import generate_recommendations, nl_to_sql

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


class QueryRequest(BaseModel):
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
    meta = scan_schema()
    return {"ok": True, "tables": len(meta["tables"])}


@app.get("/db/recommend")
async def db_recommend():
    recs = generate_recommendations()
    return {"recommendations": recs}


@app.post("/db/query")
async def db_query(req: QueryRequest):
    sql = nl_to_sql(req.question)
    df = execute_query(sql)
    data = df.to_csv(index=False).encode("utf-8")
    analysis = analyze(data, "query_result.csv")
    try:
        spec = generate_spec_with_llm(analysis)
    except Exception as e:
        print(f"LLM failed, falling back to template: {e}")
        spec = generate_spec(analysis)
    return {"spec": spec, "analysis": analysis, "sql": sql}
