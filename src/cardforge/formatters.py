from __future__ import annotations

import json
from html import escape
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


def format_html(result: ValidationResult) -> str:
    """Render a self-contained, shareable readiness report."""
    status = "PASS" if result.passed else "FAIL"
    status_class = "pass" if result.passed else "fail"
    rows = []
    for issue in result.issues:
        location = issue.path if issue.line is None else f"{issue.path}:{issue.line}"
        rows.append(
            "<tr>"
            f"<td><span class='severity {issue.severity}'>{escape(issue.severity)}</span></td>"
            f"<td><code>{escape(issue.rule_id)}</code></td>"
            f"<td><code>{escape(location)}</code></td>"
            f"<td>{escape(issue.message)}</td>"
            "</tr>"
        )
    issues_table = (
        "".join(rows) if rows else "<tr><td colspan='4' class='empty'>No issues found.</td></tr>"
    )
    config = escape(str(result.config_path)) if result.config_path else "not configured"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CardForge readiness report</title>
<style>
  :root {{ color-scheme: dark; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; padding: 48px 24px; background: #0b0e14; color: #e6edf3;
         font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
  main {{ max-width: 960px; margin: 0 auto; }}
  h1 {{ font-size: 28px; margin: 0 0 4px; letter-spacing: -0.02em; }}
  .sub {{ color: #8b949e; font-size: 14px; margin-bottom: 28px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 28px; }}
  .card {{ background: #161b22; border: 1px solid #30363d; border-radius: 12px; padding: 18px; }}
  .card .label {{ color: #8b949e; font-size: 12px; text-transform: uppercase; letter-spacing: .08em; }}
  .card .value {{ font-size: 26px; font-weight: 700; margin-top: 6px; }}
  .pass {{ color: #3fb950; }} .fail {{ color: #f85149; }}
  table {{ width: 100%; border-collapse: collapse; background: #161b22; border: 1px solid #30363d;
           border-radius: 12px; overflow: hidden; font-size: 14px; }}
  th, td {{ text-align: left; padding: 12px 14px; border-bottom: 1px solid #21262d; vertical-align: top; }}
  th {{ color: #8b949e; font-size: 12px; text-transform: uppercase; letter-spacing: .06em; }}
  tr:last-child td {{ border-bottom: 0; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12.5px; }}
  .severity {{ font-weight: 700; }}
  .severity.error {{ color: #f85149; }} .severity.warning {{ color: #d29922; }} .severity.info {{ color: #58a6ff; }}
  .empty {{ color: #8b949e; text-align: center; padding: 28px; }}
  footer {{ margin-top: 28px; color: #8b949e; font-size: 13px; }}
  footer a {{ color: #58a6ff; }}
</style>
</head>
<body>
<main>
  <h1>CardForge readiness report</h1>
  <div class="sub"><code>{escape(str(result.root))}</code> · config <code>{config}</code></div>
  <div class="grid">
    <div class="card"><div class="label">Result</div><div class="value {status_class}">{status}</div></div>
    <div class="card"><div class="label">Errors</div><div class="value">{result.error_count}</div></div>
    <div class="card"><div class="label">Warnings</div><div class="value">{result.warning_count}</div></div>
    <div class="card"><div class="label">Info</div><div class="value">{result.info_count}</div></div>
  </div>
  <table>
    <thead><tr><th>Severity</th><th>Rule</th><th>Location</th><th>Message</th></tr></thead>
    <tbody>{issues_table}</tbody>
  </table>
  <footer>Generated by <a href="https://github.com/rizardo-maker/Card-Forge">CardForge</a> · offline, evidence-backed trust documentation.</footer>
</main>
</body>
</html>
"""


def write_output(text: str, output: str | Path | None = None) -> None:
    if output:
        Path(output).write_text(text, encoding="utf-8")
    else:
        print(text, end="")
