from __future__ import annotations

from collections.abc import Mapping
from importlib import resources
from string import Template

from .exceptions import TemplateError


def render_template(name: str, context: Mapping[str, str]) -> str:
    try:
        template_text = (
            resources.files("cardforge").joinpath("templates", name).read_text(encoding="utf-8")
        )
    except FileNotFoundError as exc:
        raise TemplateError(f"Bundled template not found: {name}") from exc
    return Template(template_text).safe_substitute(
        {key: str(value) for key, value in context.items()}
    )
