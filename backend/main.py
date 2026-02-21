from fastapi import FastAPI, UploadFile, Query
from fastapi.middleware.cors import CORSMiddleware
from analyzer import analyze
from spec_generator import generate_spec
from llm import generate_spec_with_llm

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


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
