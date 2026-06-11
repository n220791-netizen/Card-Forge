from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

Severity = Literal["error", "warning", "info"]


@dataclass(frozen=True)
class RepoDetection:
    root: Path
    is_git_repo: bool
    has_readme: bool
    has_license_file: bool
    has_pyproject: bool
    has_package_json: bool
    has_requirements: bool
    has_github_workflows: bool
    existing_cards: tuple[str, ...]


@dataclass(frozen=True)
class WriteResult:
    path: Path
    action: Literal["created", "updated", "skipped", "would-create", "would-update"]
    reason: str = ""


@dataclass(frozen=True)
class LintIssue:
    rule_id: str
    severity: Severity
    path: str
    message: str
    line: int | None = None
    section: str | None = None

    def as_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "rule_id": self.rule_id,
            "severity": self.severity,
            "path": self.path,
            "message": self.message,
        }
        if self.line is not None:
            result["line"] = self.line
        if self.section is not None:
            result["section"] = self.section
        return result


@dataclass(frozen=True)
class ValidationResult:
    root: Path
    config_path: Path | None
    issues: tuple[LintIssue, ...] = field(default_factory=tuple)

    @property
    def error_count(self) -> int:
        return sum(1 for issue in self.issues if issue.severity == "error")

    @property
    def warning_count(self) -> int:
        return sum(1 for issue in self.issues if issue.severity == "warning")

    @property
    def info_count(self) -> int:
        return sum(1 for issue in self.issues if issue.severity == "info")

    @property
    def passed(self) -> bool:
        return self.error_count == 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "root": str(self.root),
            "config_path": str(self.config_path) if self.config_path else None,
            "passed": self.passed,
            "summary": {
                "errors": self.error_count,
                "warnings": self.warning_count,
                "info": self.info_count,
                "total": len(self.issues),
            },
            "issues": [issue.as_dict() for issue in self.issues],
        }
