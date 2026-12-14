"""Regression checks for upload responses without database or LLM calls."""

import unittest

from fastapi.testclient import TestClient

from main import app


class UploadTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()

    def test_template_upload(self):
        response = self.client.post(
            "/analyze?mode=template",
            files={"file": ("sales.csv", b"Month,Sales\n2024-01,10\n2024-02,20\n")},
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn(payload["spec"]["root"], payload["spec"]["elements"])
        self.assertEqual(payload["analysis"]["row_count"], 2)

    def test_unsupported_format_returns_readable_error_with_cors(self):
        response = self.client.post(
            "/analyze",
            files={"file": ("records.xml", b"<records />")},
            headers={"Origin": "http://localhost:5173"},
        )
        self.assertEqual(response.status_code, 415)
        self.assertIn("不支持", response.json()["detail"])
        self.assertEqual(response.headers["access-control-allow-origin"], "*")

    def test_invalid_json_returns_parse_error(self):
        response = self.client.post(
            "/analyze", files={"file": ("invalid.json", b"not json")}
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("文件解析失败", response.json()["detail"])


if __name__ == "__main__":
    unittest.main()
