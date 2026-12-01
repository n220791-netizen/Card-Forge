# Command Reference

## `cardforge analyze`

Scans a repository and prints detected evidence, including file/line references for high-confidence code signals.

| Option | Description |
|---|---|
| `--root` | Repository root |
| `--format text` | Human-readable output |
| `--format json` | Machine-readable evidence report |
| `--format markdown` | Markdown evidence report |
| `--output` | Write report to a file |


`analyze` reports provider imports, frameworks, model strings, prompt/RAG/tool signals, route surfaces, environment variable names, redacted secret-like findings, schema hints, risk signals, and readiness scores.

Examples:

```bash
cardforge analyze
cardforge analyze --format markdown --output cardforge-analysis.md
cardforge analyze --format json --output cardforge-analysis.json
```

## `cardforge init`

Creates `cardforge.toml`, selected cards, and optionally `.github/workflows/cardforge.yml`.

| Option | Description |
|---|---|
| `--magic` / `--no-magic` | Enable or disable offline repository analysis for generated cards |
| `--type` | One of `ai-application`, `model`, `dataset`, `evaluation-benchmark`, `research-repo` |
| `--name` | Project name |
| `--description` | Short project description |
| `--license` | SPDX license identifier or license name |
| `--model` / `--no-model` | Include or exclude model card |
| `--dataset` / `--no-dataset` | Include or exclude dataset card |
| `--eval` / `--no-eval` | Include or exclude evaluation card |
| `--github-action` / `--no-github-action` | Include or exclude workflow |
| `--preset` | Use a bundled or local card preset |
| `--preset-dir` | Directory of community card presets |
| `--yes` | Non-interactive defaults |
| `--force` | Overwrite existing files |
| `--dry-run` | Print actions without writing |

## `cardforge lint`

Validates trust documentation.

| Option | Description |
|---|---|
| `--config` | Path to `cardforge.toml` |
| `--format text` | Human-readable output |
| `--format json` | Machine-readable output |
| `--format sarif` | SARIF output for code scanning |
| `--output` | Write report to a file |
| `--fail-on-warnings` | Treat warnings as failing |
| `--quiet` | Suppress normal output; exit code still applies |

## `cardforge status`

Shows a compact readiness summary.

## `cardforge suggest`

Prints deterministic remediation suggestions based on lint issues.

## `cardforge export`

Writes a Markdown, JSON, or self-contained HTML report. The HTML report is a shareable,
dark-themed readiness page with inline CSS and no external assets.

```bash
cardforge export --format markdown --output cardforge-report.md
cardforge export --format json --output cardforge-report.json
cardforge export --format html --output cardforge-report.html
```

## `cardforge doctor`

Checks CardForge runtime health.

## `cardforge badge`

Renders a shields.io-compatible SVG badge, Markdown snippet, or JSON payload. With
`--status`, derives the message and color from `cardforge lint` for `--root`.

```bash
cardforge badge --format markdown
cardforge badge --format svg --output cardforge.svg
cardforge badge --status --root . --format markdown
```

See [Badges](badge.md).

## `cardforge presets`

Lists bundled presets, or presets from `--preset-dir`.

```bash
cardforge presets
cardforge presets --format json
```

See [Presets](presets.md).

## `cardforge schema`

Prints a JSON schema-like description of `cardforge.toml`.

## Exit codes

| Code | Meaning |
|---:|---|
| 0 | Command succeeded and validation passed |
| 1 | Validation completed but failed |
| 2 | CLI/configuration error |
| 130 | Interrupted by user |
