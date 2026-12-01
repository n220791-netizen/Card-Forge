from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TextIO

from .config import build_config, render_config_toml
from .constants import (
    CANONICAL_CONFIG,
    CARD_TEMPLATE_FILES,
    DEFAULT_CARD_PATHS,
    PROJECT_TYPE_DEFAULT_CARDS,
    PROJECT_TYPES,
)
from .detect import detect_repository, infer_license, infer_project_name
from .drafting import build_draft_context
from .evidence import RepoEvidence, analyze_repository
from .exceptions import CardForgeError
from .io import safe_write
from .models import WriteResult
from .presets import Preset, load_preset
from .template_loader import render_template


@dataclass(frozen=True)
class InitOptions:
    root: Path
    project_type: str | None = None
    name: str | None = None
    description: str | None = None
    license_name: str | None = None
    author: str | None = None
    repository_url: str | None = None
    model_name: str | None = None
    dataset_source: str | None = None
    include_model: bool | None = None
    include_dataset: bool | None = None
    include_eval: bool | None = None
    github_action: bool | None = None
    preset: str | None = None
    preset_dir: str | None = None
    magic: bool = True
    yes: bool = False
    force: bool = False
    dry_run: bool = False


def _can_prompt() -> bool:
    return sys.stdin.isatty()


def _prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or default


def _prompt_bool(label: str, default: bool = False) -> bool:
    suffix = "Y/n" if default else "y/N"
    value = input(f"{label} [{suffix}]: ").strip().lower()
    if not value:
        return default
    return value in {"y", "yes", "true", "1"}


def _choose_project_type(default: str = "ai-application") -> str:
    print("Project type:")
    keys = list(PROJECT_TYPES.keys())
    for index, key in enumerate(keys, start=1):
        print(f"  {index}. {key} - {PROJECT_TYPES[key]}")
    raw = _prompt("Select project type", default)
    if raw.isdigit():
        index = int(raw) - 1
        if 0 <= index < len(keys):
            return keys[index]
    return raw


def _resolve_project_type(options: InitOptions, preset: Preset | None = None) -> str:
    if options.project_type:
        project_type = options.project_type
    elif preset is not None:
        project_type = preset.project_type
    elif options.yes or not _can_prompt():
        project_type = "ai-application"
    else:
        project_type = _choose_project_type()
    if project_type not in PROJECT_TYPES:
        allowed = ", ".join(PROJECT_TYPES)
        raise CardForgeError(f"Unsupported project type '{project_type}'. Allowed: {allowed}")
    return project_type


def _resolve_bool(value: bool | None, *, prompt_label: str, default: bool, yes: bool) -> bool:
    if value is not None:
        return value
    if yes or not _can_prompt():
        return default
    return _prompt_bool(prompt_label, default)


def _selected_cards(
    project_type: str,
    options: InitOptions,
    evidence: RepoEvidence | None,
    preset: Preset | None = None,
) -> list[str]:
    if preset is not None:
        cards = list(preset.cards)
        include_model_default = "model_card" in cards
        include_eval_default = "eval_card" in cards
        include_dataset_default = "dataset_card" in cards
    else:
        cards = list(PROJECT_TYPE_DEFAULT_CARDS[project_type])
        include_model_default = "model_card" in cards or bool(evidence and evidence.ai_providers)
        include_eval_default = "eval_card" in cards or bool(evidence and evidence.eval_paths)
        include_dataset_default = "dataset_card" in cards or bool(evidence and evidence.data_files)

    include_model = _resolve_bool(
        options.include_model,
        prompt_label="Generate a model card?",
        default=include_model_default,
        yes=options.yes,
    )
    include_eval = _resolve_bool(
        options.include_eval,
        prompt_label="Generate an evaluation card?",
        default=include_eval_default,
        yes=options.yes,
    )
    include_dataset = _resolve_bool(
        options.include_dataset,
        prompt_label="Generate a dataset card?",
        default=include_dataset_default,
        yes=options.yes,
    )

    if include_model and "model_card" not in cards:
        cards.append("model_card")
    if not include_model and "model_card" in cards:
        cards.remove("model_card")

    if include_eval and "eval_card" not in cards:
        cards.append("eval_card")
    if not include_eval and "eval_card" in cards:
        cards.remove("eval_card")

    if include_dataset and "dataset_card" not in cards:
        cards.append("dataset_card")
    if not include_dataset and "dataset_card" in cards:
        cards.remove("dataset_card")

    if "limitations" not in cards:
        cards.append("limitations")

    return cards


def _safe_default(value: str | None, fallback: str) -> str:
    if value and value.strip():
        return value.strip()
    return fallback


def _initial_defaults(root: Path, evidence: RepoEvidence | None) -> dict[str, str]:
    if evidence is not None:
        return {
            "name": evidence.project_name or infer_project_name(root),
            "description": evidence.description
            or "Repository purpose was not detected from metadata.",
            "license": evidence.license_name or infer_license(root),
            "author": "Maintainer not specified",
            "repository_url": evidence.repository_url or "Not detected",
            "model_name": evidence.model_names[0]
            if evidence.model_names
            else "No model name detected during static scan",
            "dataset_source": (
                f"Detected data files: {', '.join(evidence.data_files[:8])}"
                if evidence.data_files
                else "No dataset source detected during static scan"
            ),
        }
    return {
        "name": infer_project_name(root),
        "description": "Repository purpose was not detected from metadata.",
        "license": infer_license(root),
        "author": "Maintainer not specified",
        "repository_url": "Not detected",
        "model_name": "No model name detected during static scan",
        "dataset_source": "No dataset source detected during static scan",
    }


def run_init(options: InitOptions, stdout: TextIO = sys.stdout) -> int:
    root = options.root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    preset = load_preset(options.preset, options.preset_dir) if options.preset else None
    if preset is not None:
        print(f"Preset: {preset.name} - {preset.description}", file=stdout)
    detection = detect_repository(root)
    evidence = analyze_repository(detection.root) if options.magic else None
    project_type = _resolve_project_type(options, preset)
    defaults = _initial_defaults(detection.root, evidence)

    if options.yes or not _can_prompt():
        project_name = _safe_default(options.name, defaults["name"])
        description = _safe_default(options.description, defaults["description"])
        license_name = _safe_default(options.license_name, defaults["license"])
        author = _safe_default(options.author, defaults["author"])
        repository_url = _safe_default(options.repository_url, defaults["repository_url"])
        model_name = _safe_default(options.model_name, defaults["model_name"])
        dataset_source = _safe_default(options.dataset_source, defaults["dataset_source"])
    else:
        project_name = options.name or _prompt("Project name", defaults["name"])
        description = options.description or _prompt("Short description", defaults["description"])
        license_name = options.license_name or _prompt("License", defaults["license"])
        author = options.author or _prompt("Maintainer/author", defaults["author"])
        repository_url = options.repository_url or _prompt(
            "Repository URL", defaults["repository_url"]
        )
        model_name = options.model_name or _prompt("Model provider/name", defaults["model_name"])
        dataset_source = options.dataset_source or _prompt(
            "Dataset source", defaults["dataset_source"]
        )

    github_action = _resolve_bool(
        options.github_action,
        prompt_label="Generate GitHub Action workflow for CardForge lint?",
        default=preset.github_action if preset is not None else True,
        yes=options.yes,
    )

    card_keys = _selected_cards(project_type, options, evidence, preset)
    card_keys_with_workflow = [*card_keys, "github_workflow"] if github_action else card_keys

    context = build_draft_context(
        root=detection.root,
        evidence=evidence,
        project_name=project_name,
        project_type=project_type,
        description=description,
        license_name=license_name,
        author=author,
        repository_url=repository_url,
        model_name=model_name,
        dataset_source=dataset_source,
    )

    config = build_config(
        project_name=project_name,
        project_type=project_type,
        description=description,
        license_name=license_name,
        author=author,
        repository_url=repository_url,
        card_keys=card_keys,
        github_action_enabled=github_action,
    )

    writes: list[WriteResult] = []
    for key in card_keys_with_workflow:
        template_name = CARD_TEMPLATE_FILES[key]
        target = detection.root / DEFAULT_CARD_PATHS[key]
        rendered = render_template(template_name, context)
        writes.append(safe_write(target, rendered, force=options.force, dry_run=options.dry_run))

    config_text = render_config_toml(config)
    writes.append(
        safe_write(
            detection.root / CANONICAL_CONFIG,
            config_text,
            force=options.force,
            dry_run=options.dry_run,
        )
    )

    print("CardForge initialized", file=stdout)
    print(f"Root: {detection.root}", file=stdout)
    print(f"Mode: {'magic repo scan' if options.magic else 'template-only'}", file=stdout)
    if evidence is not None:
        print(
            "Detected: "
            f"AI={', '.join(evidence.ai_providers) or 'none'}; "
            f"frameworks={', '.join(evidence.frameworks) or 'none'}; "
            f"data_files={len(evidence.data_files)}; "
            f"eval_paths={len(evidence.eval_paths)}",
            file=stdout,
        )
    if not detection.is_git_repo:
        print("Note: this directory is not inside a Git repository.", file=stdout)
    print("", file=stdout)
    print("Files:", file=stdout)
    for result in writes:
        rel = result.path.relative_to(detection.root)
        suffix = f" ({result.reason})" if result.reason else ""
        print(f"  {result.action:12} {rel}{suffix}", file=stdout)
    print("", file=stdout)
    print("Next:", file=stdout)
    print("  1. Review generated claims and edit anything the scanner could not know.", file=stdout)
    print("  2. Run: cardforge lint", file=stdout)
    print("  3. Run: cardforge status", file=stdout)
    print("  4. Commit the generated trust documentation.", file=stdout)
    return 0
