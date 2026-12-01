from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any

from .constants import CARD_TEMPLATE_FILES, PROJECT_TYPES
from .exceptions import CardForgeError


@dataclass(frozen=True)
class Preset:
    """A community-contributable bundle of CardForge defaults."""

    name: str
    description: str
    project_type: str
    cards: tuple[str, ...]
    github_action: bool = True
    source: str = "bundled"

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "project_type": self.project_type,
            "cards": list(self.cards),
            "github_action": self.github_action,
            "source": self.source,
        }


class PresetError(CardForgeError):
    """Raised when a preset cannot be loaded or is invalid."""


def _builtin_preset_dir() -> Path:
    return Path(str(resources.files("cardforge").joinpath("presets")))


def _preset_paths(preset_dir: str | Path | None) -> list[Path]:
    if preset_dir is None:
        directory = _builtin_preset_dir()
        if not directory.is_dir():
            return []
        return sorted(directory.glob("*.json"))
    directory = Path(preset_dir)
    if not directory.is_dir():
        raise PresetError(f"Preset directory not found: {directory}")
    return sorted(directory.glob("*.json"))


def _load_preset_file(path: Path, source: str) -> Preset:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise PresetError(f"Could not read preset {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise PresetError(f"Invalid JSON in preset {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise PresetError(f"Preset {path} must be a JSON object")

    name = str(data.get("name") or path.stem).strip()
    description = str(data.get("description") or "").strip() or "No description provided."
    project_type = str(data.get("project_type") or "").strip()
    if project_type not in PROJECT_TYPES:
        allowed = ", ".join(sorted(PROJECT_TYPES))
        raise PresetError(f"Preset '{name}': project_type must be one of: {allowed}")

    raw_cards = data.get("cards")
    if not isinstance(raw_cards, list) or not raw_cards:
        raise PresetError(f"Preset '{name}': cards must be a non-empty list")
    cards: list[str] = []
    for card in raw_cards:
        card_name = str(card).strip()
        if card_name not in CARD_TEMPLATE_FILES:
            allowed_cards = ", ".join(sorted(CARD_TEMPLATE_FILES))
            raise PresetError(
                f"Preset '{name}': unknown card '{card_name}'. Allowed: {allowed_cards}"
            )
        if card_name == "github_workflow":
            raise PresetError(
                f"Preset '{name}': use github_action instead of listing github_workflow"
            )
        if card_name not in cards:
            cards.append(card_name)

    github_action = bool(data.get("github_action", True))
    return Preset(
        name=name,
        description=description,
        project_type=project_type,
        cards=tuple(cards),
        github_action=github_action,
        source=source,
    )


def list_presets(preset_dir: str | Path | None = None) -> list[Preset]:
    presets: list[Preset] = []
    for path in _preset_paths(preset_dir):
        source = "bundled" if preset_dir is None else str(Path(preset_dir))
        presets.append(_load_preset_file(path, source))
    if not presets:
        raise PresetError("No presets found. Add a JSON preset or use --preset-dir.")
    return presets


def load_preset(name: str, preset_dir: str | Path | None = None) -> Preset:
    for preset in list_presets(preset_dir):
        if preset.name == name:
            return preset
    available = ", ".join(preset.name for preset in list_presets(preset_dir))
    raise PresetError(f"Unknown preset '{name}'. Available: {available}")
