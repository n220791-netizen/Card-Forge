from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from cardforge.cli import main
from cardforge.exceptions import CardForgeError
from cardforge.presets import list_presets, load_preset


class CardForgePresetTests(unittest.TestCase):
    def test_bundled_presets_are_discoverable(self) -> None:
        presets = list_presets()
        names = {preset.name for preset in presets}
        self.assertIn("rag-app", names)
        self.assertIn("minimal", names)
        self.assertGreaterEqual(len(presets), 6)

    def test_load_known_preset(self) -> None:
        preset = load_preset("rag-app")
        self.assertEqual(preset.project_type, "ai-application")
        self.assertIn("dataset_card", preset.cards)

    def test_unknown_preset_raises(self) -> None:
        with self.assertRaises(CardForgeError):
            load_preset("does-not-exist")

    def test_local_preset_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "custom.json"
            path.write_text(
                json.dumps(
                    {
                        "name": "custom",
                        "description": "A custom pack.",
                        "project_type": "model",
                        "cards": ["model_card", "limitations"],
                        "github_action": False,
                    }
                ),
                encoding="utf-8",
            )
            preset = load_preset("custom", tmp)
            self.assertEqual(preset.project_type, "model")
            self.assertFalse(preset.github_action)

    def test_invalid_preset_card_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text(
                json.dumps(
                    {
                        "name": "bad",
                        "project_type": "model",
                        "cards": ["not_a_card"],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(CardForgeError):
                list_presets(tmp)

    def test_init_with_preset_generates_preset_cards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Demo\n\nA demo project.\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            code = main(
                [
                    "init",
                    "--root",
                    str(root),
                    "--preset",
                    "minimal",
                    "--name",
                    "Demo",
                    "--yes",
                ]
            )
            self.assertEqual(code, 0)
            self.assertTrue((root / "AI_PROJECT_CARD.md").exists())
            self.assertTrue((root / "docs" / "limitations.md").exists())
            self.assertFalse((root / "MODEL_CARD.md").exists())
            self.assertFalse((root / ".github" / "workflows" / "cardforge.yml").exists())

    def test_presets_command_json(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = main(["presets", "--format", "json"])
        self.assertEqual(code, 0)
        payload = json.loads(buffer.getvalue())
        self.assertIsInstance(payload, list)
        self.assertIn("name", payload[0])


if __name__ == "__main__":
    unittest.main()
