from __future__ import annotations

import json
import platform
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, TextIO

from . import __version__
from .badges import (
    BADGE_COLORS,
    DEFAULT_URL,
    build_badge_json,
    build_badge_markdown,
    build_badge_svg,
)
from .config import load_config
from .evidence import RepoEvidence, analyze_repository
from .exceptions import CardForgeError
from .formatters import format_html, format_json, format_sarif, format_text, write_output
from .models import ValidationResult
from .presets import list_presets
from .template_loader import render_template
from .validator import collect_issues


@dataclass(frozen=True)
class AnalyzeOptions:
    root: Path
    output_format: Literal["text", "json", "markdown"] = "text"
    output: str | None = None


@dataclass(frozen=True)
class LintOptions:
    root: Path
    config: str | None = None
    output_format: Literal["text", "json", "sarif"] = "text"
    output: str | None = None
    fail_on_warnings: bool = False
    quiet: bool = False


@dataclass(frozen=True)
class StatusOptions:
    root: Path
    config: str | None = None
    output_format: Literal["text", "json"] = "text"


@dataclass(frozen=True)
class ExportOptions:
    root: Path
    config: str | None = None
    output_format: Literal["markdown", "json", "html"] = "markdown"
    output: str | None = None


@dataclass(frozen=True)
class BadgeOptions:
    label: str = "cardforge"
    message: str = "verified"
    color: str = "brightgreen"
    style: str = "flat"
    output_format: Literal["svg", "markdown", "json"] = "svg"
    output: str | None = None
    url: str = DEFAULT_URL
    status: bool = False
    root: Path = Path(".")


@dataclass(frozen=True)
class PresetOptions:
    output_format: Literal["text", "json"] = "text"
    preset_dir: str | None = None


def _format_result(result: ValidationResult, output_format: str) -> str:
    if output_format == "json":
        return format_json(result)
    if output_format == "sarif":
        return format_sarif(result)
    return format_text(result)


def run_analyze(options: AnalyzeOptions) -> int:
    evidence = analyze_repository(options.root)
    if options.output_format == "json":
        text = json.dumps(evidence.as_dict(), indent=2, sort_keys=True) + "\n"
    elif options.output_format == "markdown":
        text = _markdown_evidence(evidence)
    else:
        text = _text_evidence(evidence)
    write_output(text, options.output)
    return 0


def _hit_ref(hit: object) -> str:
    ref = hit.ref() if hasattr(hit, "ref") else str(getattr(hit, "path", "unknown"))
    name = str(getattr(hit, "name", "signal"))
    detail = str(getattr(hit, "detail", ""))
    confidence = str(getattr(hit, "confidence", ""))
    text = f"{ref} - {name}"
    if detail:
        text += f": {detail}"
    if confidence:
        text += f" ({confidence})"
    return text


def _text_evidence(evidence: RepoEvidence) -> str:
    lines = [
        "CardForge repository analysis",
        f"Root: {evidence.root}",
        f"Project: {evidence.project_name}",
        f"Description: {evidence.description}",
        f"License: {evidence.license_name}",
        f"Repository URL: {evidence.repository_url}",
        f"Files scanned: {evidence.scanned_files} text file(s); skipped: {evidence.skipped_files}",
        f"Evidence confidence: {evidence.confidence_score}/100",
        f"Release readiness: {evidence.readiness_score}/100",
        "",
        f"Languages: {', '.join(evidence.languages) or 'none detected'}",
        f"Frameworks: {', '.join(evidence.frameworks) or 'none detected'}",
        f"AI/model signals: {', '.join(evidence.ai_providers) or 'none detected'}",
        f"Model names: {', '.join(evidence.model_names) or 'none detected'}",
        f"Routes/API surfaces: {', '.join(evidence.routes[:20]) or 'none detected'}",
        f"Entry points: {', '.join(evidence.entrypoints[:15]) or 'none detected'}",
        f"Data files: {len(evidence.data_files)} detected",
        f"Schema hints: {len(evidence.data_schema_hits)} detected",
        f"Prompt signals: {len(evidence.prompt_hits)} detected",
        f"RAG/vector signals: {len(evidence.rag_hits)} detected",
        f"Tool/agent signals: {len(evidence.tool_hits)} detected",
        f"Secret-like findings: {len(evidence.secret_hits)} detected",
        f"Eval paths: {len(evidence.eval_paths)} detected",
        f"Test paths: {len(evidence.test_paths)} detected",
        f"Workflows: {len(evidence.workflow_paths)} detected",
        "",
        "Top provider evidence:",
    ]
    lines.extend(
        f"  - {_hit_ref(hit)}" for hit in evidence.provider_hits[:12]
    ) if evidence.provider_hits else lines.append("  - none detected")
    lines.append("")
    lines.append("Top model/prompt/retrieval/tool evidence:")
    combined = evidence.model_hits + evidence.prompt_hits + evidence.rag_hits + evidence.tool_hits
    lines.extend(f"  - {_hit_ref(hit)}" for hit in combined[:16]) if combined else lines.append(
        "  - none detected"
    )
    lines.append("")
    lines.append("Risk signals:")
    if evidence.risk_signals:
        lines.extend(f"  - {risk}" for risk in evidence.risk_signals)
    else:
        lines.append("  - none detected")
    if evidence.notes:
        lines.append("")
        lines.append("Notes:")
        lines.extend(f"  - {note}" for note in evidence.notes)
    return "\n".join(lines) + "\n"


def _markdown_evidence(evidence: RepoEvidence) -> str:
    def bullets(items: tuple[object, ...] | list[object]) -> list[str]:
        return [f"- {item}" for item in items] if items else ["- None detected"]

    def hit_bullets(items: tuple[object, ...] | list[object]) -> list[str]:
        return [f"- {_hit_ref(hit)}" for hit in items] if items else ["- None detected"]

    combined = evidence.model_hits + evidence.prompt_hits + evidence.rag_hits + evidence.tool_hits
    lines = [
        "# CardForge Repository Analysis",
        "",
        f"- **Root:** `{evidence.root}`",
        f"- **Project:** {evidence.project_name}",
        f"- **Description:** {evidence.description}",
        f"- **License:** {evidence.license_name}",
        f"- **Repository URL:** {evidence.repository_url}",
        f"- **Files scanned:** {evidence.scanned_files}",
        f"- **Files skipped:** {evidence.skipped_files}",
        f"- **Evidence confidence:** {evidence.confidence_score}/100",
        f"- **Release readiness:** {evidence.readiness_score}/100",
        "",
        "## Detected stack",
        "",
        f"- **Languages:** {', '.join(evidence.languages) or 'none detected'}",
        f"- **Frameworks:** {', '.join(evidence.frameworks) or 'none detected'}",
        f"- **AI/model signals:** {', '.join(evidence.ai_providers) or 'none detected'}",
        f"- **Model names:** {', '.join(evidence.model_names) or 'none detected'}",
        f"- **Routes/API surfaces:** {', '.join(evidence.routes[:20]) or 'none detected'}",
        f"- **Entry points:** {', '.join(evidence.entrypoints[:15]) or 'none detected'}",
        "",
        "## Evidence with file references",
        "",
        "### Providers and frameworks",
        "",
        *hit_bullets(list((evidence.provider_hits + evidence.framework_hits)[:30])),
        "",
        "### Model, prompt, retrieval, and tools",
        "",
        *hit_bullets(list(combined[:30])),
        "",
        "### Environment variables",
        "",
        *hit_bullets(list(evidence.env_var_hits[:30])),
        "",
        "### Routes and external calls",
        "",
        *hit_bullets(list((evidence.route_hits + evidence.external_call_hits)[:30])),
        "",
        "### Data schema hints",
        "",
        *hit_bullets(list(evidence.data_schema_hits[:30])),
        "",
        "### Secret-like findings",
        "",
        *hit_bullets(list(evidence.secret_hits[:30])),
        "",
        "## Risk signals",
        "",
        *bullets(list(evidence.risk_signals)),
        "",
        "## Important paths",
        "",
        "### Data files",
        "",
        *bullets(list(evidence.data_files[:40])),
        "",
        "### Evaluation paths",
        "",
        *bullets(list(evidence.eval_paths[:40])),
        "",
        "### Test paths",
        "",
        *bullets(list(evidence.test_paths[:40])),
        "",
    ]
    return "\n".join(lines)


def run_lint(options: LintOptions) -> int:
    result = collect_issues(options.root, options.config)
    text = _format_result(result, options.output_format)
    if not options.quiet:
        write_output(text, options.output)
    if result.error_count > 0:
        return 1
    if options.fail_on_warnings and result.warning_count > 0:
        return 1
    return 0


def run_status(options: StatusOptions, stdout: TextIO | None = None) -> int:
    out = stdout if stdout is not None else sys.stdout
    result = collect_issues(options.root, options.config)
    if options.output_format == "json":
        out.write(format_json(result))
        return 0 if result.passed else 1

    out.write("CardForge status\n")
    out.write(f"Root: {result.root}\n")
    if result.config_path:
        out.write(f"Config: {result.config_path}\n")
    out.write(f"Result: {'ready' if result.passed else 'needs attention'}\n")
    out.write(
        f"Issues: {result.error_count} error(s), {result.warning_count} warning(s), {result.info_count} info\n"
    )
    if result.issues:
        out.write("\nTop issues:\n")
        for issue in result.issues[:10]:
            out.write(f"  - {issue.severity}: {issue.path}: {issue.message}\n")
    return 0 if result.passed else 1


def run_doctor(root: Path, stdout: TextIO | None = None) -> int:
    out = stdout if stdout is not None else sys.stdout
    checks = []
    checks.append(("python_version", sys.version_info >= (3, 11), platform.python_version()))
    try:
        render_template("AI_PROJECT_CARD.md.tmpl", {"project_name": "check"})
        templates_ok = True
        templates_detail = "bundled templates readable"
    except Exception as exc:  # pragma: no cover - defensive
        templates_ok = False
        templates_detail = str(exc)
    checks.append(("templates", templates_ok, templates_detail))
    try:
        load_config(root)
        config_ok = True
        config_detail = "configuration readable"
    except Exception as exc:
        # A plain CardForge installation or source checkout may not itself be a
        # configured target repository. That should not make runtime health fail.
        config_ok = True
        config_detail = f"no target config loaded: {exc}"
    checks.append(("config", config_ok, config_detail))

    out.write(f"CardForge {__version__} doctor\n")
    ok = True
    for name, passed, detail in checks:
        ok = ok and passed
        status = "ok" if passed else "fail"
        out.write(f"  {status:4} {name:16} {detail}\n")
    return 0 if ok else 1


def run_export(options: ExportOptions) -> int:
    result = collect_issues(options.root, options.config)
    if options.output_format == "json":
        text = format_json(result)
        default_name = "cardforge-report.json"
    elif options.output_format == "html":
        text = format_html(result)
        default_name = "cardforge-report.html"
    else:
        text = _markdown_report(result)
        default_name = "cardforge-report.md"
    write_output(text, options.output or default_name)
    return 0 if result.passed else 1


def _markdown_report(result: ValidationResult) -> str:
    lines = [
        "# CardForge Report",
        "",
        f"- **Root:** `{result.root}`",
        f"- **Config:** `{result.config_path}`",
        f"- **Result:** {'PASS' if result.passed else 'FAIL'}",
        f"- **Errors:** {result.error_count}",
        f"- **Warnings:** {result.warning_count}",
        f"- **Info:** {result.info_count}",
        "",
        "## Issues",
        "",
    ]
    if not result.issues:
        lines.append("No issues found.")
    else:
        lines.append("| Severity | Rule | Path | Message |")
        lines.append("|---|---|---|---|")
        for issue in result.issues:
            location = issue.path if issue.line is None else f"{issue.path}:{issue.line}"
            msg = issue.message.replace("|", "\\|")
            lines.append(f"| {issue.severity} | `{issue.rule_id}` | `{location}` | {msg} |")
    lines.append("")
    return "\n".join(lines)


def run_badge(options: BadgeOptions, stdout: TextIO = sys.stdout) -> int:
    label = options.label
    message = options.message
    color = options.color
    if options.status:
        result = collect_issues(options.root)
        if result.passed:
            message = "verified"
            color = "brightgreen"
        else:
            message = f"{result.error_count} issues"
            color = "red"
    if color not in BADGE_COLORS:
        allowed = ", ".join(sorted(BADGE_COLORS))
        raise CardForgeError(f"Unknown badge color '{color}'. Allowed: {allowed}")
    if options.style not in {"flat", "flat-square", "plastic"}:
        raise CardForgeError("Badge style must be one of: flat, flat-square, plastic")
    if options.output_format == "svg":
        text = build_badge_svg(label=label, message=message, color=color, style=options.style)
    elif options.output_format == "markdown":
        text = build_badge_markdown(label=label, message=message, color=color, url=options.url)
    else:
        text = build_badge_json(
            label=label, message=message, color=color, style=options.style, url=options.url
        )
    write_output(text, options.output)
    return 0


def run_presets(options: PresetOptions, stdout: TextIO | None = None) -> int:
    out = stdout if stdout is not None else sys.stdout
    presets = list_presets(options.preset_dir)
    if options.output_format == "json":
        out.write(
            json.dumps([preset.as_dict() for preset in presets], indent=2, sort_keys=True) + "\n"
        )
        return 0
    out.write("CardForge presets\n")
    for preset in presets:
        out.write(f"  {preset.name:22} {preset.project_type:22} {preset.description}\n")
        out.write(
            f"    cards: {', '.join(preset.cards)}; "
            f"github_action={str(preset.github_action).lower()}; source={preset.source}\n"
        )
    out.write("\nUse: cardforge init --preset <name>\n")
    return 0


def run_schema(stdout: TextIO | None = None) -> int:
    out = stdout or sys.stdout
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "CardForge configuration",
        "type": "object",
        "required": ["project", "cards"],
        "properties": {
            "project": {
                "type": "object",
                "required": ["name", "type", "description", "license"],
                "properties": {
                    "name": {"type": "string"},
                    "type": {
                        "type": "string",
                        "enum": [
                            "ai-application",
                            "model",
                            "dataset",
                            "evaluation-benchmark",
                            "research-repo",
                        ],
                    },
                    "description": {"type": "string"},
                    "license": {"type": "string"},
                    "author": {"type": "string"},
                    "repository_url": {"type": "string"},
                },
            },
            "cards": {"type": "object", "additionalProperties": {"type": "string"}},
            "requirements": {"type": "object"},
            "github": {"type": "object"},
        },
    }
    out.write(json.dumps(schema, indent=2, sort_keys=True) + "\n")
    return 0


def run_suggest(root: Path, config: str | None = None, stdout: TextIO | None = None) -> int:
    out = stdout if stdout is not None else sys.stdout
    result = collect_issues(root, config)
    out.write("CardForge suggestions\n")
    if not result.issues:
        out.write("No suggestions. Repository appears release-ready under current rules.\n")
        return 0
    for issue in result.issues:
        suggestion = _suggestion_for(issue.rule_id)
        out.write(f"\n- {issue.path}: {issue.message}\n")
        out.write(f"  Suggestion: {suggestion}\n")
    return 0 if result.passed else 1


def _suggestion_for(rule_id: str) -> str:
    suggestions = {
        "repo.readme_missing": "Add README.md with purpose, installation, usage, and maintenance notes.",
        "repo.license_missing": "Add a LICENSE file using a standard SPDX-compatible license.",
        "card.missing": "Run cardforge init again or create the configured card manually.",
        "card.section_missing": "Add the missing Markdown heading exactly as configured in cardforge.toml.",
        "card.section_empty": "Write concrete project-specific content under this section; avoid generic filler.",
        "card.placeholder": "Replace placeholder text with factual project-specific documentation.",
        "config.placeholder": "Edit cardforge.toml and replace TO COMPLETE values.",
        "github.workflow_missing": "Regenerate with cardforge init --force or add .github/workflows/cardforge.yml.",
    }
    return suggestions.get(rule_id, "Inspect the file and update it to satisfy the rule.")
