from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cardforge.badges import build_badge_json, build_badge_markdown, build_badge_svg
from cardforge.cli import main
from cardforge.commands import BadgeOptions, run_badge


class CardForgeBadgeTests(unittest.TestCase):
    def test_svg_badge_is_self_contained_and_escaped(self) -> None:
        svg = build_badge_svg(label="card<forge>", message="verified", color="blue")
        self.assertIn("<svg", svg)
        self.assertIn("card&lt;forge&gt;", svg)
        self.assertIn('fill="#007ec6"', svg)
        self.assertTrue(svg.endswith("</svg>\n"))

    def test_svg_badge_rejects_unknown_color(self) -> None:
        with self.assertRaises(ValueError):
            build_badge_svg(color="not-a-color")

    def test_markdown_badge_links_back(self) -> None:
        markdown = build_badge_markdown(
            label="cardforge", message="verified", url="https://example.invalid"
        )
        self.assertIn("[![cardforge: verified]", markdown)
        self.assertIn("https://example.invalid", markdown)

    def test_json_badge_contains_svg(self) -> None:
        payload = json.loads(build_badge_json())
        self.assertEqual(payload["label"], "cardforge")
        self.assertIn("<svg", payload["svg"])

    def test_badge_command_writes_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "cardforge.svg"
            code = main(["badge", "--output", str(output)])
            self.assertEqual(code, 0)
            self.assertIn("<svg", output.read_text(encoding="utf-8"))

    def test_badge_status_reflects_lint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "cardforge.toml").write_text(
                "[project]\n"
                'name = "Demo"\n'
                'type = "ai-application"\n'
                'description = "Demo project."\n'
                'license = "MIT"\n'
                "[cards]\n"
                'ai_project_card = "AI_PROJECT_CARD.md"\n',
                encoding="utf-8",
            )
            buffer = io.StringIO()
            with redirect_stdout(buffer):
                code = run_badge(BadgeOptions(status=True, root=root, output_format="markdown"))
            self.assertEqual(code, 0)
            self.assertIn("red", buffer.getvalue())


if __name__ == "__main__":
    unittest.main()
