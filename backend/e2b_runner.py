import os
import json
import base64
import httpx
from openai import OpenAI
from dotenv import load_dotenv
from e2b_code_interpreter import Sandbox

load_dotenv()

client = OpenAI(
    api_key=os.getenv("LLM_API_KEY"),
    base_url=os.getenv("LLM_BASE_URL"),
    http_client=httpx.Client(trust_env=False),
)

MAX_STEPS = 6

AGENT_PROMPT = """You are a Deep Research Agent for data analysis. You work iteratively: plan, execute code, observe results, then decide next steps.

You have a dataset at '/tmp/data.csv'. You are inside a Python sandbox with pandas, matplotlib, scipy, sklearn available.

At each step, respond with a JSON object:
{
  "thought": "What I learned and what I want to do next",
  "code": "python code to execute (or empty string if done)",
  "done": false
}

When your analysis is complete, set done=true and include a final summary:
{
  "thought": "Final comprehensive summary of all findings",
  "code": "",
  "done": true
}

Rules:
1. Start by exploring the data (shape, columns, dtypes, basic stats).
2. Each step should build on previous results. Don't repeat work.
3. Save charts to '/tmp/chart_N.png' (increment N). Use plt.savefig() then plt.close().
4. Print results so you can observe them in the next step.
5. If code errors, fix it in the next step.
6. Use the SAME LANGUAGE as the user question for all text output.
7. Output ONLY valid JSON, no other text."""


def _parse_response(text: str) -> dict:
    text = text.strip()
    if "```" in text:
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"thought": text, "code": "", "done": True}


def _run_code(sbx: Sandbox, code: str, chart_idx: int) -> dict:
    execution = sbx.run_code(code)
    stdout = "\n".join(execution.logs.stdout) if execution.logs.stdout else ""
    result_text = execution.text or ""
    output = (stdout + "\n" + result_text).strip()
    error = execution.error.value if execution.error else ""

    charts = []
    for i in range(chart_idx, chart_idx + 5):
        try:
            content = sbx.files.read(f"/tmp/chart_{i}.png", format="bytes")
            charts.append(base64.b64encode(content).decode())
        except Exception:
            break

    return {"output": output, "error": error, "charts": charts}


def deep_analyze(data_csv: str, question: str) -> dict:
    sbx = Sandbox.create()
    steps = []
    chart_idx = 0

    try:
        sbx.files.write("/tmp/data.csv", data_csv)
        messages = [
            {"role": "system", "content": AGENT_PROMPT},
            {"role": "user", "content": f"Dataset preview:\n{data_csv[:5000]}\n\nQuestion: {question}"},
        ]

        for step_num in range(MAX_STEPS):
            resp = client.chat.completions.create(
                model=os.getenv("LLM_MODEL", "claude-opus-4-6-thinking"),
                messages=messages,
                max_tokens=2048,
            )
            reply = resp.choices[0].message.content
            parsed = _parse_response(reply)

            step = {"step": step_num + 1, "thought": parsed.get("thought", "")}

            if parsed.get("done") or not parsed.get("code", "").strip():
                steps.append(step)
                break

            result = _run_code(sbx, parsed["code"], chart_idx)
            chart_idx += len(result["charts"])

            step["code"] = parsed["code"]
            step["output"] = result["output"]
            step["error"] = result["error"]
            step["charts"] = result["charts"]
            steps.append(step)

            # Feed results back to LLM
            observation = f"Output:\n{result['output']}"
            if result["error"]:
                observation += f"\nError:\n{result['error']}"
            messages.append({"role": "assistant", "content": reply})
            messages.append({"role": "user", "content": observation})

    finally:
        sbx.kill()

    return {"steps": steps}