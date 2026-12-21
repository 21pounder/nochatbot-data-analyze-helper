"""Regression checks for the iterative file analysis API and sandbox lifecycle."""

import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
import pandas as pd

from analysis_agent import AnalysisTools, describe
from main import app


def reply(*calls, content=None):
    message = SimpleNamespace(content=content, tool_calls=[
        SimpleNamespace(id=f"call_{index}", function=SimpleNamespace(name=name, arguments=json.dumps(args)))
        for index, (name, args) in enumerate(calls)
    ])
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class AgentTests(unittest.TestCase):
    def test_small_aggregate_preview_has_all_rows(self):
        frame = pd.DataFrame({"month": [f"2024-{month:02}" for month in range(1, 13)], "sales": range(12)})
        result = describe(frame, 30)
        self.assertEqual(result["row_count"], 12)
        self.assertEqual(result["preview"][-1], ["2024-12", 11])
        self.assertFalse(result["preview_truncated"])

    @patch("analysis_agent.client")
    def test_join_aggregate_and_chart(self, client):
        complete = client.with_options.return_value.chat.completions.create
        complete.side_effect = [
            reply(("inspect_data", {"source": "S1", "purpose": "检查订单"})),
            reply(("join_tables", {"left": "S1", "right": "S2", "left_on": ["id"], "right_on": ["id"],
                                  "how": "inner", "relationship": "many_to_one", "purpose": "关联地区"})),
            reply(("group_by", {"source": "A1", "by": ["region"], "aggregations": [
                {"column": "sales", "op": "sum", "name": "total"}], "sort_by": "total", "descending": True,
                                "purpose": "按地区汇总销售额"})),
            reply(content="分析完成，但格式不正确"),
            reply(("finish_analysis", {"findings": [{"text": "East: 30", "sources": ["A2"]}],
                                       "limitations": [], "charts": [{"result": "A2", "type": "BarChart",
                                       "title": "地区销售额", "x": "region", "y": ["total"]}]})),
        ]
        api = TestClient(app)
        try:
            response = api.post("/analyze/files", data={"question": "哪个地区销售额最高？"}, files=[
                ("files", ("orders.csv", b"id,sales\n1,10\n1,20\n2,5\n")),
                ("files", ("regions.csv", b"id,region\n1,East\n2,West\n")),
            ])
        finally:
            api.close()
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(len(payload["analysis_steps"]), 3)
        self.assertEqual(payload["sources"][-1]["rows"], [["East", 30], ["West", 5]])
        self.assertEqual(payload["findings"][0]["sources"], ["A2"])
        chart = next(item for item in payload["spec"]["elements"].values() if item["type"] == "BarChart")
        self.assertEqual(chart["props"]["datasets"][0]["data"], [30, 5])
        messages = complete.call_args.kwargs["messages"]
        self.assertTrue(any(message["role"] == "tool" and '"result_id": "A2"' in message["content"] for message in messages))
        self.assertEqual(complete.call_args.kwargs["tool_choice"]["function"]["name"], "finish_analysis")

    @patch("analysis_agent.Sandbox")
    def test_python_sandbox_disabled_network_and_cleanup(self, sandbox_cls):
        source = {"id": "S1", "frame": pd.DataFrame({"sales": [10, 20]})}
        tools = AnalysisTools([source])
        sandbox = sandbox_cls.create.return_value
        sandbox.run_code.return_value = SimpleNamespace(error=None, text="", logs=SimpleNamespace(
            stdout=['{"columns":["sum"],"data":[[30]]}']))
        try:
            result = tools.execute("run_python", {"sources": ["S1"], "code": "print(result)", "purpose": "计算"})
            self.assertEqual(result["preview"], [[30]])
            sandbox_cls.create.assert_called_once_with(timeout=300, secure=True, allow_internet_access=False)
            sandbox.files.write.assert_called_once_with("/tmp/S1.csv", "sales\n10\n20\n")
        finally:
            tools.close()
        sandbox.kill.assert_called_once()

    def test_template_sample_upload(self):
        sample = Path(__file__).resolve().parents[1] / "sample_data" / "sales_data.csv"
        api = TestClient(app)
        try:
            response = api.post("/analyze/files?mode=template", files={"files": (sample.name, sample.read_bytes())})
        finally:
            api.close()
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertIn(payload["spec"]["root"], payload["spec"]["elements"])
        self.assertEqual(payload["analysis_steps"], [])


if __name__ == "__main__":
    unittest.main()
