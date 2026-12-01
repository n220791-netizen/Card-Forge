from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from cardforge.cli import main
from cardforge.validator import collect_issues


class CardForgeInitAndLintTests(unittest.TestCase):
    def test_init_generates_expected_files_without_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Demo\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")

            code = main(
                [
                    "init",
                    "--root",
                    str(root),
                    "--type",
                    "ai-application",
                    "--name",
                    "Demo Assistant",
                    "--description",
                    "A documented AI assistant.",
                    "--license",
                    "MIT",
                    "--author",
                    "Test Maintainer",
                    "--repository-url",
                    "https://example.invalid/demo",
                    "--yes",
                ]
            )
            self.assertEqual(code, 0)
            self.assertTrue((root / "cardforge.toml").exists())
            self.assertTrue((root / "AI_PROJECT_CARD.md").exists())
            self.assertTrue((root / "MODEL_CARD.md").exists())
            self.assertTrue((root / "EVAL_CARD.md").exists())
            self.assertTrue((root / "docs" / "limitations.md").exists())
            self.assertTrue((root / ".github" / "workflows" / "cardforge.yml").exists())

            before = (root / "AI_PROJECT_CARD.md").read_text(encoding="utf-8")
            (root / "AI_PROJECT_CARD.md").write_text("custom", encoding="utf-8")
            code = main(
                [
                    "init",
                    "--root",
                    str(root),
                    "--type",
                    "ai-application",
                    "--name",
                    "Demo Assistant",
                    "--yes",
                ]
            )
            self.assertEqual(code, 0)
            self.assertEqual((root / "AI_PROJECT_CARD.md").read_text(encoding="utf-8"), "custom")
            self.assertNotEqual(before, "custom")

    def test_magic_init_generates_completed_cards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "# Demo Dataset\n\nA dataset-style repository used to test CardForge generated trust documentation.\n",
                encoding="utf-8",
            )
            (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            (root / "data").mkdir()
            (root / "data" / "sample.csv").write_text(
                "id,text,label\n1,hello,greeting\n", encoding="utf-8"
            )
            main(
                [
                    "init",
                    "--root",
                    str(root),
                    "--type",
                    "dataset",
                    "--name",
                    "Demo Dataset",
                    "--description",
                    "A dataset for tests.",
                    "--license",
                    "MIT",
                    "--author",
                    "Test Maintainer",
                    "--repository-url",
                    "https://example.invalid/demo",
                    "--yes",
                ]
            )
            result = collect_issues(root)
            self.assertEqual(result.error_count, 0, [issue.as_dict() for issue in result.issues])
            card_text = (root / "DATASET_CARD.md").read_text(encoding="utf-8")
            self.assertIn("data/sample.csv", card_text)
            self.assertNotIn("TO COMPLETE", card_text)

    def test_lint_passes_for_completed_minimal_dataset_project(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Dataset\nUseful docs.\n", encoding="utf-8")
            (root / "LICENSE").write_text("MIT License\n", encoding="utf-8")
            (root / "DATASET_CARD.md").write_text(
                """# Dataset Card

## Dataset Details

Name, version, maintainer, source, and license are documented.

## Dataset Description

The dataset contains synthetic records for testing documentation workflows.

## Collection Method

Records are generated from deterministic fixtures.

## Data Fields

Fields include id, text, label, and source.

## Intended Use

The dataset is intended for CLI validation tests and examples.

## Limitations

The dataset is small and not representative of real users.

## Privacy and Consent

The dataset is synthetic and contains no personal data.

## License

MIT.

## Citation

Cite this repository.
""",
                encoding="utf-8",
            )
            (root / "docs").mkdir()
            (root / "docs" / "limitations.md").write_text(
                """# Limitations

## Known Limitations

Small synthetic scope.

## Reliability Boundaries

Only validates expected docs behavior.

## Human Review

Maintainers review release changes.

## Security and Privacy Risks

No sensitive data is present.

## Future Work

Add broader examples.
""",
                encoding="utf-8",
            )
            (root / "cardforge.toml").write_text(
                """[project]
name = "Dataset Project"
type = "dataset"
description = "A completed dataset project."
license = "MIT"
author = "Maintainer"
repository_url = "https://example.invalid/dataset"

[cards]
dataset_card = "DATASET_CARD.md"
limitations = "docs/limitations.md"

[requirements]
require_readme = true
require_license_file = true
fail_on_todos = true
require_non_empty_sections = true

[requirements.required_sections.dataset_card]
sections = ["Dataset Details", "Dataset Description", "Collection Method", "Data Fields", "Intended Use", "Limitations", "Privacy and Consent", "License", "Citation"]

[requirements.required_sections.limitations]
sections = ["Known Limitations", "Reliability Boundaries", "Human Review", "Security and Privacy Risks", "Future Work"]

[github]
action_enabled = false
""",
                encoding="utf-8",
            )
            result = collect_issues(root)
            self.assertEqual(result.error_count, 0, [issue.as_dict() for issue in result.issues])

    def test_json_output_is_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            code = main(
                [
                    "lint",
                    "--root",
                    str(root),
                    "--format",
                    "json",
                    "--output",
                    str(root / "out.json"),
                ]
            )
            self.assertEqual(code, 1)
            payload = json.loads((root / "out.json").read_text(encoding="utf-8"))
            self.assertIn("issues", payload)
            self.assertFalse(payload["passed"])


if __name__ == "__main__":
    unittest.main()
