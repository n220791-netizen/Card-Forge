from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .config import load_config
from .constants import KNOWN_LICENSE_FILES, PLACEHOLDER_PATTERNS, README_FILES
from .models import LintIssue, ValidationResult

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


def _norm_heading(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[`*_#:\-.]+", "", value)
    value = re.sub(r"\s+", " ", value)
    return value


def _headings(text: str) -> dict[str, int]:
    result: dict[str, int] = {}
    for line_number, line in enumerate(text.splitlines(), start=1):
        match = _HEADING_RE.match(line.strip())
        if not match:
            continue
        heading = _norm_heading(match.group(2))
        result.setdefault(heading, line_number)
    return result


def _section_text(text: str, section_name: str) -> tuple[int | None, str]:
    lines = text.splitlines()
    wanted = _norm_heading(section_name)
    start: int | None = None
    start_level: int | None = None
    for idx, line in enumerate(lines):
        match = _HEADING_RE.match(line.strip())
        if not match:
            continue
        heading = _norm_heading(match.group(2))
        if start is None and heading == wanted:
            start = idx
            start_level = len(match.group(1))
            continue
        if start is not None and len(match.group(1)) <= (start_level or 6):
            return start + 1, "\n".join(lines[start + 1 : idx]).strip()
    if start is None:
        return None, ""
    return start + 1, "\n".join(lines[start + 1 :]).strip()


def _has_any(root: Path, names: tuple[str, ...]) -> bool:
    return any((root / name).exists() for name in names)


def _is_placeholder_text(text: str) -> bool:
    upper = text.upper()
    return any(pattern in upper for pattern in PLACEHOLDER_PATTERNS)


def _looks_empty_section(text: str) -> bool:
    stripped_lines = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line in {"-", "*", "_"}:
            continue
        if line.startswith("<!--") and line.endswith("-->"):
            continue
        stripped_lines.append(line)
    if not stripped_lines:
        return True
    normalized = " ".join(stripped_lines).upper()
    return normalized in {"TODO", "TBD", "TO COMPLETE", "NOT PROVIDED"}


def _line_number_for_pattern(text: str, pattern: str) -> int | None:
    upper_pattern = pattern.upper()
    for line_number, line in enumerate(text.splitlines(), start=1):
        if upper_pattern in line.upper():
            return line_number
    return None


def _iter_card_paths(config: dict[str, Any]) -> list[tuple[str, str]]:
    cards = config.get("cards", {})
    return [(str(key), str(path)) for key, path in cards.items() if key != "github_workflow"]


def _config_bool(config: dict[str, Any], key: str, default: bool) -> bool:
    requirements = config.get("requirements", {})
    value = requirements.get(key, default) if isinstance(requirements, dict) else default
    return bool(value)


def _required_sections(config: dict[str, Any], card_key: str) -> list[str]:
    requirements = config.get("requirements", {})
    if not isinstance(requirements, dict):
        return []
    required_sections = requirements.get("required_sections", {})
    if not isinstance(required_sections, dict):
        return []
    entry = required_sections.get(card_key, {})
    if isinstance(entry, dict):
        sections = entry.get("sections", [])
    else:
        sections = entry
    if not isinstance(sections, list):
        return []
    return [str(section) for section in sections]


def collect_issues(root: Path | str = ".", config_path: str | Path | None = None) -> ValidationResult:
    root_path = Path(root).resolve()
    issues: list[LintIssue] = []
    try:
        config, loaded_path = load_config(root_path, config_path)
    except Exception as exc:  # user-facing validation should report config errors as lint errors
        return ValidationResult(
            root=root_path,
            config_path=None,
            issues=(
                LintIssue(
                    rule_id="config.load",
                    severity="error",
                    path=str(config_path or "cardforge.toml"),
                    message=str(exc),
                ),
            ),
        )

    project = config.get("project", {})
    for field in ("name", "type", "description", "license"):
        value = str(project.get(field, "")).strip()
        if not value:
            issues.append(
                LintIssue(
                    rule_id="config.project_field",
                    severity="error",
                    path=str(loaded_path.relative_to(root_path)),
                    message=f"project.{field} is required",
                )
            )
        elif _is_placeholder_text(value):
            issues.append(
                LintIssue(
                    rule_id="config.placeholder",
                    severity="error",
                    path=str(loaded_path.relative_to(root_path)),
                    message=f"project.{field} still contains placeholder text",
                )
            )

    if _config_bool(config, "require_readme", True) and not _has_any(root_path, README_FILES):
        issues.append(
            LintIssue(
                rule_id="repo.readme_missing",
                severity="warning",
                path="README.md",
                message="Repository README was not found",
            )
        )

    if _config_bool(config, "require_license_file", True) and not _has_any(root_path, KNOWN_LICENSE_FILES):
        issues.append(
            LintIssue(
                rule_id="repo.license_missing",
                severity="error",
                path="LICENSE",
                message="Repository license file was not found",
            )
        )

    fail_on_todos = _config_bool(config, "fail_on_todos", True)
    require_non_empty_sections = _config_bool(config, "require_non_empty_sections", True)

    for card_key, relative_path in _iter_card_paths(config):
        path = root_path / relative_path
        if not path.exists():
            issues.append(
                LintIssue(
                    rule_id="card.missing",
                    severity="error",
                    path=relative_path,
                    message=f"Configured card '{card_key}' does not exist",
                )
            )
            continue
        if not path.is_file():
            issues.append(
                LintIssue(
                    rule_id="card.not_file",
                    severity="error",
                    path=relative_path,
                    message=f"Configured card '{card_key}' is not a file",
                )
            )
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        headings = _headings(text)
        for section in _required_sections(config, card_key):
            normalized = _norm_heading(section)
            if normalized not in headings:
                issues.append(
                    LintIssue(
                        rule_id="card.section_missing",
                        severity="error",
                        path=relative_path,
                        message=f"Missing required section: {section}",
                        section=section,
                    )
                )
                continue
            if require_non_empty_sections:
                line, body = _section_text(text, section)
                if _looks_empty_section(body):
                    issues.append(
                        LintIssue(
                            rule_id="card.section_empty",
                            severity="error",
                            path=relative_path,
                            message=f"Required section is empty or placeholder-only: {section}",
                            line=line,
                            section=section,
                        )
                    )
        if fail_on_todos:
            for pattern in PLACEHOLDER_PATTERNS:
                line = _line_number_for_pattern(text, pattern)
                if line is not None:
                    issues.append(
                        LintIssue(
                            rule_id="card.placeholder",
                            severity="error",
                            path=relative_path,
                            message=f"Placeholder text remains: {pattern}",
                            line=line,
                        )
                    )
                    break
        for match in _LINK_RE.finditer(text):
            target = match.group(2).strip()
            if not target or target == "#":
                issues.append(
                    LintIssue(
                        rule_id="card.link_empty",
                        severity="warning",
                        path=relative_path,
                        message=f"Empty markdown link target for '{match.group(1)}'",
                    )
                )

    github = config.get("github", {})
    if isinstance(github, dict) and github.get("action_enabled"):
        workflow = root_path / ".github" / "workflows" / "cardforge.yml"
        if not workflow.exists():
            issues.append(
                LintIssue(
                    rule_id="github.workflow_missing",
                    severity="warning",
                    path=".github/workflows/cardforge.yml",
                    message="github.action_enabled is true but CardForge workflow is missing",
                )
            )

    return ValidationResult(root=root_path, config_path=loaded_path, issues=tuple(issues))
