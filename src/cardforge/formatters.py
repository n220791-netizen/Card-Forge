from __future__ import annotations

import json
from pathlib import Path

from .models import ValidationResult


def format_text(result: ValidationResult) -> str:
    lines: list[str] = []
    status = "PASS" if result.passed else "FAIL"
    lines.append(f"CardForge lint: {status}")
    lines.append(f"Root: {result.root}")
    if result.config_path:
        lines.append(f"Config: {result.config_path}")
    lines.append(
        f"Summary: {result.error_count} error(s), {result.warning_count} warning(s), {result.info_count} info"
    )
    if result.issues:
        lines.append("")
        for issue in result.issues:
            location = issue.path
            if issue.line is not None:
                location = f"{location}:{issue.line}"
            section = f" [{issue.section}]" if issue.section else ""
            lines.append(
                f"{issue.severity.upper():7} {issue.rule_id:26} {location}{section} - {issue.message}"
            )
    return "\n".join(lines) + "\n"


def format_json(result: ValidationResult) -> str:
    return json.dumps(result.as_dict(), indent=2, sort_keys=True) + "\n"


def format_sarif(result: ValidationResult) -> str:
    rules: dict[str, dict[str, object]] = {}
    sarif_results = []
    for issue in result.issues:
        rules.setdefault(
            issue.rule_id,
            {
                "id": issue.rule_id,
                "name": issue.rule_id,
                "shortDescription": {"text": issue.rule_id},
                "defaultConfiguration": {
                    "level": "error" if issue.severity == "error" else "warning"
                },
            },
        )
        sarif_results.append(
            {
                "ruleId": issue.rule_id,
                "level": "error" if issue.severity == "error" else "warning",
                "message": {"text": issue.message},
                "locations": [
                    {
                        "physicalLocation": {
                            "artifactLocation": {"uri": issue.path},
                            "region": {"startLine": issue.line or 1},
                        }
                    }
                ],
            }
        )
    payload = {
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": [
            {
                "tool": {
                    "driver": {
                        "name": "CardForge",
                        "informationUri": "https://github.com/rizardo-maker/Card-Forge",
                        "rules": list(rules.values()),
                    }
                },
                "results": sarif_results,
            }
        ],
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"


def write_output(text: str, output: str | Path | None = None) -> None:
    if output:
        Path(output).write_text(text, encoding="utf-8")
    else:
        print(text, end="")
