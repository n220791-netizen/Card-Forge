from __future__ import annotations

from pathlib import Path

from .constants import DEFAULT_CARD_PATHS, KNOWN_LICENSE_FILES, README_FILES
from .models import RepoDetection


def find_repo_root(start: Path | str = ".") -> Path:
    """Return the nearest parent containing .git, or the resolved start path."""
    current = Path(start).resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate
    return current


def _has_any(root: Path, names: tuple[str, ...]) -> bool:
    return any((root / name).exists() for name in names)


def detect_repository(start: Path | str = ".") -> RepoDetection:
    root = find_repo_root(start)
    existing_cards = tuple(
        key for key, rel_path in DEFAULT_CARD_PATHS.items() if (root / rel_path).exists()
    )
    return RepoDetection(
        root=root,
        is_git_repo=(root / ".git").exists(),
        has_readme=_has_any(root, README_FILES),
        has_license_file=_has_any(root, KNOWN_LICENSE_FILES),
        has_pyproject=(root / "pyproject.toml").exists(),
        has_package_json=(root / "package.json").exists(),
        has_requirements=(root / "requirements.txt").exists(),
        has_github_workflows=(root / ".github" / "workflows").exists(),
        existing_cards=existing_cards,
    )


def infer_project_name(root: Path) -> str:
    return root.name.replace("_", "-").replace(" ", "-") or "my-ai-project"


def infer_license(root: Path) -> str:
    for name in KNOWN_LICENSE_FILES:
        path = root / name
        if not path.exists() or not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")[:4096].lower()
        if "apache license" in text and "version 2.0" in text:
            return "Apache-2.0"
        if "mit license" in text:
            return "MIT"
        if "gnu general public license" in text and "version 3" in text:
            return "GPL-3.0-only"
        if "bsd 3-clause" in text:
            return "BSD-3-Clause"
    return "Not declared"
