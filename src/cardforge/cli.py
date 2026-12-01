from __future__ import annotations

import argparse
from pathlib import Path

from . import __version__
from .badges import DEFAULT_URL
from .commands import (
    AnalyzeOptions,
    BadgeOptions,
    ExportOptions,
    LintOptions,
    PresetOptions,
    StatusOptions,
    run_analyze,
    run_badge,
    run_doctor,
    run_export,
    run_lint,
    run_presets,
    run_schema,
    run_status,
    run_suggest,
)
from .constants import PROJECT_TYPES
from .exceptions import CardForgeError
from .initializer import InitOptions, run_init


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cardforge",
        description="Trust and release-readiness checks for AI repositories.",
    )
    parser.add_argument("--version", action="version", version=f"cardforge {__version__}")

    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze_parser = subparsers.add_parser(
        "analyze", help="Scan a repository and print CardForge evidence"
    )
    analyze_parser.add_argument("--root", default=".", help="Repository root")
    analyze_parser.add_argument(
        "--format", dest="output_format", choices=("text", "json", "markdown"), default="text"
    )
    analyze_parser.add_argument("--output", help="Write output to file")

    init_parser = subparsers.add_parser(
        "init", help="Generate AI project cards and CardForge config"
    )
    init_parser.add_argument("--root", default=".", help="Repository root or target directory")
    init_parser.add_argument(
        "--type", dest="project_type", choices=sorted(PROJECT_TYPES), help="Project type"
    )
    init_parser.add_argument("--name", help="Project name")
    init_parser.add_argument("--description", help="Short project description")
    init_parser.add_argument(
        "--license", dest="license_name", help="SPDX license identifier or license name"
    )
    init_parser.add_argument("--author", help="Maintainer or author")
    init_parser.add_argument("--repository-url", help="Repository URL")
    init_parser.add_argument("--model-name", help="Model provider/name to place in generated cards")
    init_parser.add_argument(
        "--dataset-source", help="Dataset/source description to place in generated cards"
    )
    init_parser.add_argument(
        "--model", dest="include_model", action=argparse.BooleanOptionalAction, default=None
    )
    init_parser.add_argument(
        "--dataset", dest="include_dataset", action=argparse.BooleanOptionalAction, default=None
    )
    init_parser.add_argument(
        "--eval", dest="include_eval", action=argparse.BooleanOptionalAction, default=None
    )
    init_parser.add_argument(
        "--github-action", dest="github_action", action=argparse.BooleanOptionalAction, default=None
    )
    init_parser.add_argument(
        "--preset", help="Use a bundled or local card preset (see: cardforge presets)"
    )
    init_parser.add_argument("--preset-dir", help="Directory of community card presets")
    init_parser.add_argument(
        "--magic",
        dest="magic",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Use offline repository analysis to draft evidence-backed cards",
    )
    init_parser.add_argument(
        "--yes", "-y", action="store_true", help="Use defaults for missing answers"
    )
    init_parser.add_argument(
        "--force", action="store_true", help="Overwrite existing generated files"
    )
    init_parser.add_argument(
        "--dry-run", action="store_true", help="Show files that would be written"
    )

    lint_parser = subparsers.add_parser("lint", help="Validate configured cards")
    lint_parser.add_argument("--root", default=".", help="Repository root")
    lint_parser.add_argument("--config", help="Path to cardforge.toml")
    lint_parser.add_argument(
        "--format", dest="output_format", choices=("text", "json", "sarif"), default="text"
    )
    lint_parser.add_argument("--output", help="Write output to file")
    lint_parser.add_argument("--fail-on-warnings", action="store_true")
    lint_parser.add_argument("--quiet", action="store_true")

    status_parser = subparsers.add_parser("status", help="Show compact repository readiness status")
    status_parser.add_argument("--root", default=".", help="Repository root")
    status_parser.add_argument("--config", help="Path to cardforge.toml")
    status_parser.add_argument(
        "--format", dest="output_format", choices=("text", "json"), default="text"
    )

    suggest_parser = subparsers.add_parser(
        "suggest", help="Print deterministic remediation suggestions"
    )
    suggest_parser.add_argument("--root", default=".", help="Repository root")
    suggest_parser.add_argument("--config", help="Path to cardforge.toml")

    export_parser = subparsers.add_parser("export", help="Export a lint report")
    export_parser.add_argument("--root", default=".", help="Repository root")
    export_parser.add_argument("--config", help="Path to cardforge.toml")
    export_parser.add_argument(
        "--format", dest="output_format", choices=("markdown", "json", "html"), default="markdown"
    )
    export_parser.add_argument("--output", help="Output file path")

    doctor_parser = subparsers.add_parser("doctor", help="Check CardForge runtime health")
    doctor_parser.add_argument("--root", default=".", help="Repository root")

    badge_parser = subparsers.add_parser(
        "badge", help="Generate a CardForge README badge (SVG, Markdown, or JSON)"
    )
    badge_parser.add_argument("--label", default="cardforge", help="Badge label")
    badge_parser.add_argument("--message", default="verified", help="Badge message")
    badge_parser.add_argument("--color", default="brightgreen", help="Badge color")
    badge_parser.add_argument("--style", choices=("flat", "flat-square", "plastic"), default="flat")
    badge_parser.add_argument(
        "--format", dest="output_format", choices=("svg", "markdown", "json"), default="svg"
    )
    badge_parser.add_argument("--output", help="Write badge to a file")
    badge_parser.add_argument("--url", default=DEFAULT_URL, help="Link target for Markdown badges")
    badge_parser.add_argument(
        "--status",
        action="store_true",
        help="Derive the badge from cardforge lint for the target repository",
    )
    badge_parser.add_argument("--root", default=".", help="Repository root used with --status")

    presets_parser = subparsers.add_parser("presets", help="List available card presets")
    presets_parser.add_argument(
        "--format", dest="output_format", choices=("text", "json"), default="text"
    )
    presets_parser.add_argument("--preset-dir", help="Directory of community card presets")

    subparsers.add_parser("schema", help="Print JSON schema for cardforge.toml")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "analyze":
            return run_analyze(
                AnalyzeOptions(
                    root=Path(args.root),
                    output_format=args.output_format,
                    output=args.output,
                )
            )
        if args.command == "init":
            return run_init(
                InitOptions(
                    root=Path(args.root),
                    project_type=args.project_type,
                    name=args.name,
                    description=args.description,
                    license_name=args.license_name,
                    author=args.author,
                    repository_url=args.repository_url,
                    model_name=args.model_name,
                    dataset_source=args.dataset_source,
                    include_model=args.include_model,
                    include_dataset=args.include_dataset,
                    include_eval=args.include_eval,
                    github_action=args.github_action,
                    preset=args.preset,
                    preset_dir=args.preset_dir,
                    magic=args.magic,
                    yes=args.yes,
                    force=args.force,
                    dry_run=args.dry_run,
                )
            )
        if args.command == "lint":
            return run_lint(
                LintOptions(
                    root=Path(args.root),
                    config=args.config,
                    output_format=args.output_format,
                    output=args.output,
                    fail_on_warnings=args.fail_on_warnings,
                    quiet=args.quiet,
                )
            )
        if args.command == "status":
            return run_status(
                StatusOptions(
                    root=Path(args.root), config=args.config, output_format=args.output_format
                )
            )
        if args.command == "suggest":
            return run_suggest(Path(args.root), args.config)
        if args.command == "export":
            return run_export(
                ExportOptions(
                    root=Path(args.root),
                    config=args.config,
                    output_format=args.output_format,
                    output=args.output,
                )
            )
        if args.command == "doctor":
            return run_doctor(Path(args.root))
        if args.command == "badge":
            return run_badge(
                BadgeOptions(
                    label=args.label,
                    message=args.message,
                    color=args.color,
                    style=args.style,
                    output_format=args.output_format,
                    output=args.output,
                    url=args.url,
                    status=args.status,
                    root=Path(args.root),
                )
            )
        if args.command == "presets":
            return run_presets(
                PresetOptions(output_format=args.output_format, preset_dir=args.preset_dir)
            )
        if args.command == "schema":
            return run_schema()
    except KeyboardInterrupt:
        print("Interrupted")
        return 130
    except CardForgeError as exc:
        print(f"cardforge: {exc}")
        return 2
    return 2
