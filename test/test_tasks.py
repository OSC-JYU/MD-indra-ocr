import asyncio
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException, UploadFile

_output = tempfile.TemporaryDirectory()
unittest.addModuleCleanup(_output.cleanup)
with patch.dict(os.environ, {"OUTPUT_DIR": _output.name}):
    import api


class TaskTests(unittest.IsolatedAsyncioTestCase):
    def test_descriptor_separates_image_and_pdf_options(self):
        tasks = api.load_service_descriptor()["tasks"]
        for suffix in ("markdown", "text", "json"):
            image = tasks[f"ocr_{suffix}"]
            pdf = tasks[f"pdf_{suffix}"]
            self.assertEqual(image["supported_types"], ["image"])
            self.assertEqual(pdf["supported_types"], ["pdf", "original-pdf"])
            for key in ("params", "params_help"):
                self.assertNotIn("mode", image.get(key, {}))
                self.assertNotIn("max_pages", image.get(key, {}))
            self.assertEqual(pdf["params"]["mode"], "auto")
            self.assertEqual(pdf["params_help"]["mode"]["default"], "auto")
            self.assertIn("max_pages", pdf["params_help"])

    async def test_tasks_keep_output_formats_and_pdf_mode(self):
        expected = {"markdown": ("md", "ocr.md"), "text": ("text", "ocr.txt"), "json": ("json", "ocr.json")}
        with patch.object(api, "_job_slots", asyncio.Semaphore(1)), patch.object(api, "run_ocr", return_value="result") as run_ocr:
            for prefix in ("ocr", "pdf"):
                for suffix, (fmt, filename) in expected.items():
                    with self.subTest(task=f"{prefix}_{suffix}"):
                        params = {"mode": "text", "max_pages": 2} if prefix == "pdf" else {}
                        message = UploadFile(file=io.BytesIO(json.dumps({"task": {
                            "id": f"{prefix}_{suffix}", "params": params,
                        }}).encode()), filename="message.json")
                        content = UploadFile(file=io.BytesIO(b"input"), filename="input")
                        response = await api.process(message, content)
                        self.assertTrue(response["response"]["uri"].endswith("/" + filename))
                        self.assertEqual(run_ocr.call_args.args[1], fmt)
                        self.assertEqual(run_ocr.call_args.args[2], "text" if prefix == "pdf" else "auto")
                        self.assertEqual(run_ocr.call_args.args[6], 2 if prefix == "pdf" else 0)
                        output = Path(_output.name) / response["response"]["uri"].removeprefix("/files/")
                        self.assertEqual(output.read_text(), "result")

    async def test_existing_task_still_accepts_queued_pdf_mode(self):
        message = UploadFile(file=io.BytesIO(json.dumps({"task": {
            "id": "ocr_text", "params": {"mode": "text"},
        }}).encode()), filename="message.json")
        content = UploadFile(file=io.BytesIO(b"input"), filename="input")
        with patch.object(api, "_job_slots", asyncio.Semaphore(1)), patch.object(api, "run_ocr", return_value="result") as run_ocr:
            await api.process(message, content)
            self.assertEqual(run_ocr.call_args.args[2], "text")

    async def test_unknown_task_is_rejected(self):
        message = UploadFile(file=io.BytesIO(b'{"task":{"id":"unknown"}}'), filename="message.json")
        content = UploadFile(file=io.BytesIO(b"input"), filename="input")
        with self.assertRaises(HTTPException) as error:
            await api.process(message, content)
        self.assertEqual(error.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
