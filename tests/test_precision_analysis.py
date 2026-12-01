from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from cardforge.cli import main
from cardforge.evidence import analyze_repository


class CardForgePrecisionAnalysisTests(unittest.TestCase):
    def test_precise_static_analysis_extracts_file_line_evidence(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "# AIVA\n\nAn AI assistant using retrieval and tool calling.\n", encoding="utf-8"
            )
            (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            (root / "requirements.txt").write_text(
                "fastapi\nopenai\nlangchain\nchromadb\n", encoding="utf-8"
            )
            (root / "app").mkdir()
            (root / "app" / "main.py").write_text(
                "import os\n"
                "from fastapi import FastAPI\n"
                "from openai import OpenAI\n\n"
                "app = FastAPI()\n"
                'client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))\n'
                'model_name = "gpt-4o-mini"\n'
                'SYSTEM_PROMPT = "You are a careful assistant."\n\n'
                '@app.post("/chat")\n'
                "def chat(payload: dict):\n"
                "    retriever = vectorstore.as_retriever()\n"
                "    return client.chat.completions.create(model=model_name, messages=[])\n",
                encoding="utf-8",
            )
            (root / "data").mkdir()
            (root / "data" / "faq.csv").write_text(
                "id,question,answer\n1,hello,hi\n", encoding="utf-8"
            )
            (root / "evals").mkdir()
            (root / "evals" / "golden.jsonl").write_text(
                json.dumps({"input": "hi", "expected": "hello"}) + "\n", encoding="utf-8"
            )
            (root / "tests").mkdir()
            (root / "tests" / "test_app.py").write_text(
                "def test_smoke():\n    assert True\n", encoding="utf-8"
            )

            evidence = analyze_repository(root)

            self.assertIn("OpenAI", evidence.ai_providers)
            self.assertIn("FastAPI", evidence.frameworks)
            self.assertIn("gpt-4o-mini", evidence.model_names)
            self.assertIn("POST /chat", evidence.routes)
            self.assertTrue(
                any(hit.path == "app/main.py" and hit.line for hit in evidence.provider_hits)
            )
            self.assertTrue(any(hit.name == "OPENAI_API_KEY" for hit in evidence.env_var_hits))
            self.assertTrue(
                any("id, question, answer" in hit.detail for hit in evidence.data_schema_hits)
            )
            self.assertGreaterEqual(evidence.confidence_score, 80)

    def test_generated_cards_include_precise_codebase_analysis(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "# Assistant\n\nA FastAPI assistant.\n", encoding="utf-8"
            )
            (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            (root / "app.py").write_text(
                "from fastapi import FastAPI\n"
                "import openai\n"
                "app = FastAPI()\n"
                'model_name = "gpt-test"\n'
                '@app.get("/health")\n'
                'def health(): return {"ok": True}\n',
                encoding="utf-8",
            )
            code = main(
                [
                    "init",
                    "--root",
                    str(root),
                    "--type",
                    "ai-application",
                    "--name",
                    "Assistant",
                    "--yes",
                    "--force",
                ]
            )
            self.assertEqual(code, 0)
            card = (root / "AI_PROJECT_CARD.md").read_text(encoding="utf-8")
            self.assertIn("## Codebase Analysis", card)
            self.assertIn("app.py", card)
            self.assertIn("GET /health", card)
            self.assertIn("gpt-test", card)


if __name__ == "__main__":
    unittest.main()
