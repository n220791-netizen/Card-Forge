from __future__ import annotations

from pathlib import Path

from .models import WriteResult


def safe_write(path: Path, content: str, *, force: bool = False, dry_run: bool = False) -> WriteResult:
    path = path.resolve()
    exists = path.exists()
    if exists and not force:
        return WriteResult(path=path, action="skipped", reason="file exists; use --force to overwrite")
    action = "would-update" if exists else "would-create"
    if dry_run:
        return WriteResult(path=path, action=action)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return WriteResult(path=path, action="updated" if exists else "created")
