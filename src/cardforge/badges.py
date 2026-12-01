from __future__ import annotations

import json
from xml.sax.saxutils import escape

BADGE_COLORS: dict[str, str] = {
    "brightgreen": "#4c1",
    "green": "#97ca00",
    "yellow": "#dfb317",
    "orange": "#fe7d37",
    "red": "#e05d44",
    "blue": "#007ec6",
    "purple": "#9f7cf5",
    "grey": "#555",
    "gray": "#555",
    "lightgrey": "#9f9f9f",
    "lightgray": "#9f9f9f",
}

DEFAULT_URL = "https://github.com/rizardo-maker/Card-Forge"

_FONT_FAMILY = "Verdana,Geneva,DejaVu Sans,sans-serif"


def _escape_xml(value: str) -> str:
    return escape(value, {'"': "&quot;"})


def _text_width(value: str) -> int:
    """Approximate shields.io badge width for an 11px Verdana label."""
    width = 0
    for char in value:
        if char in "iljtfr.,;:|!`' ":
            width += 4
        elif char in "mwMW@":
            width += 9
        elif char.isupper():
            width += 8
        else:
            width += 7
    return width


def _segment_width(value: str) -> int:
    return _text_width(value) + 10


def _shield_slug(value: str) -> str:
    """Encode text for a shields.io badge path segment."""
    replacements = {"-": "--", "_": "__", " ": "_", "/": "/", ".": "."}
    return "".join(replacements.get(char, char) for char in value)


def build_badge_svg(
    *,
    label: str = "cardforge",
    message: str = "verified",
    color: str = "brightgreen",
    style: str = "flat",
) -> str:
    """Render a self-contained shields.io-compatible SVG badge."""
    if color not in BADGE_COLORS:
        allowed = ", ".join(sorted(BADGE_COLORS))
        raise ValueError(f"Unknown badge color '{color}'. Allowed: {allowed}")
    if style not in {"flat", "flat-square", "plastic"}:
        raise ValueError("Badge style must be one of: flat, flat-square, plastic")

    label_width = _segment_width(label)
    message_width = _segment_width(message)
    total_width = label_width + message_width
    radius = 0 if style == "flat-square" else 3
    gradient = ""

    if style == "plastic":
        gradient = (
            '<linearGradient id="g" x2="0" y2="100%">'
            '<stop offset="0" stop-color="#fff" stop-opacity=".7"/>'
            '<stop offset=".1" stop-color="#aaa" stop-opacity=".1"/>'
            '<stop offset=".9" stop-color="#000" stop-opacity=".1"/>'
            '<stop offset="1" stop-color="#000" stop-opacity=".2"/>'
            "</linearGradient>"
        )
    else:
        gradient = (
            '<linearGradient id="g" x2="0" y2="100%">'
            '<stop offset="0" stop-color="#bbb" stop-opacity=".1"/>'
            '<stop offset="1" stop-opacity=".1"/>'
            "</linearGradient>"
        )

    label_x = label_width / 2
    message_x = label_width + message_width / 2
    label_text = _escape_xml(label)
    message_text = _escape_xml(message)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_width}" height="20" '
        f'role="img" aria-label="{label_text}: {message_text}">\n'
        f"  <title>{label_text}: {message_text}</title>\n"
        f"  {gradient}\n"
        f'  <clipPath id="r"><rect width="{total_width}" height="20" rx="{radius}" fill="#fff"/></clipPath>\n'
        f'  <g clip-path="url(#r)">\n'
        f'    <rect width="{label_width}" height="20" fill="#555"/>\n'
        f'    <rect x="{label_width}" width="{message_width}" height="20" fill="{BADGE_COLORS[color]}"/>\n'
        f'    <rect width="{total_width}" height="20" fill="url(#g)"/>\n'
        f"  </g>\n"
        f'  <g fill="#fff" text-anchor="middle" font-family="{_FONT_FAMILY}" font-size="11">\n'
        f'    <text x="{label_x}" y="15" fill="#010101" fill-opacity=".3">{label_text}</text>\n'
        f'    <text x="{label_x}" y="14">{label_text}</text>\n'
        f'    <text x="{message_x}" y="15" fill="#010101" fill-opacity=".3">{message_text}</text>\n'
        f'    <text x="{message_x}" y="14">{message_text}</text>\n'
        f"  </g>\n"
        f"</svg>\n"
    )


def build_badge_markdown(
    *,
    label: str = "cardforge",
    message: str = "verified",
    color: str = "brightgreen",
    url: str = DEFAULT_URL,
) -> str:
    """Return a Markdown badge snippet that links back to CardForge."""
    path = f"{_shield_slug(label)}-{_shield_slug(message)}-{color}"
    alt = f"{label}: {message}"
    return f"[![{alt}](https://img.shields.io/badge/{path})]({url})"


def build_badge_json(
    *,
    label: str = "cardforge",
    message: str = "verified",
    color: str = "brightgreen",
    style: str = "flat",
    url: str = DEFAULT_URL,
) -> str:
    payload = {
        "schemaVersion": 1,
        "label": label,
        "message": message,
        "color": color,
        "style": style,
        "url": url,
        "svg": build_badge_svg(label=label, message=message, color=color, style=style),
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"
