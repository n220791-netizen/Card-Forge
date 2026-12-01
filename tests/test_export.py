from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from cardforge.cli import main
from cardforge.formatters import format_html
from cardforge.models import LintIssue, ValidationResult


class CardForgeExportTests(unittest.TestCase):
    def test_export_html_writes_shareable_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = root / "report.html"
            code = main(
                ["export", "--root", str(root), "--format", "html", "--output", str(output)]
            )
            self.assertEqual(code, 1)
            html = output.read_text(encoding="utf-8")
            self.assertIn("<!doctype html>", html)
            self.assertIn("CardForge readiness report", html)
            self.assertIn("FAIL", html)

    def test_html_report_escapes_issue_text(self) -> None:
        result = ValidationResult(
            root=Path("."),
            config_path=None,
            issues=(
                LintIssue(
                    rule_id="card.placeholder",
                    severity="error",
                    path="AI_PROJECT_CARD.md",
                    message="<script>alert('xss')</script>",
                ),
            ),
        )
        html = format_html(result)
        self.assertNotIn("<script>alert", html)
        self.assertIn("&lt;script&gt;", html)

    def test_export_default_filename_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            code = main(["export", "--root", str(root), "--format", "html"])
            self.assertEqual(code, 1)
            self.assertTrue(Path("cardforge-report.html").exists())
            Path("cardforge-report.html").unlink()


if __name__ == "__main__":
    unittest.main()
