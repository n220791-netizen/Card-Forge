from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cardforge.cli import main


class CardForgeCliSmokeTests(unittest.TestCase):
    def test_schema_command_outputs_json_schema(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(["schema"])
        self.assertEqual(code, 0)
        self.assertIn("CardForge configuration", buffer.getvalue())

    def test_version_raises_system_exit_zero(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            main(["--version"])
        self.assertEqual(ctx.exception.code, 0)

    def test_analyze_command_outputs_evidence(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(["analyze", "--root", "."])
        self.assertEqual(code, 0)
        self.assertIn("CardForge repository analysis", buffer.getvalue())
        self.assertIn("AI/model signals", buffer.getvalue())

    def test_analyze_detects_ai_imports_without_api_keys(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "# Assistant\n\nA small AI assistant example for scanner testing.\n",
                encoding="utf-8",
            )
            (root / "app.py").write_text(
                'import openai\nmodel_name = "gpt-test"\n', encoding="utf-8"
            )
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = main(["analyze", "--root", str(root)])
            self.assertEqual(code, 0)
            output = buffer.getvalue()
            self.assertIn("OpenAI", output)
            self.assertIn("gpt-test", output)


if __name__ == "__main__":
    unittest.main()
