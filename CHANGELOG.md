# Changelog

All notable changes to CardForge are documented here. The format is inspired by
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [1.4.0] - 2026-12-01

### Added

- `cardforge badge` — generate a self-contained shields.io-compatible SVG badge, a Markdown
  snippet, or a JSON payload. `--status` derives the badge from `cardforge lint` for any
  repository, so a README badge can reflect real release-readiness.
- `cardforge presets` and `cardforge init --preset <name>` — a community preset registry of
  JSON card packs (`src/cardforge/presets/`), including `rag-app`, `model-release`,
  `dataset-release`, `evaluation-benchmark`, `research-repo`, `minimal`, and `ci-gated`.
- `--preset-dir` for loading presets from a local or community directory.
- Bundled Apache-2.0 license text so GitHub license detection resolves correctly.
- Dockerfile and `.devcontainer/devcontainer.json` for one-command local and cloud setup.
- GitHub issue templates (bug, feature, preset submission) and a pull request template.
- This changelog.

### Fixed

- The repository now passes its own `cardforge lint` gate; `AI_PROJECT_CARD.md` is committed.
- Resolved a `line` variable shadowing bug in the static scanner that broke `mypy --strict`.
- Corrected package, citation, SARIF, and configuration URLs to the canonical repository.
- `ruff` and `mypy --strict` now pass and run in CI.

## [1.3.0] - 2026-06-12

### Added

- Initial public release: `analyze`, `init`, `lint`, `status`, `suggest`, `export`, `doctor`,
  and `schema` commands.
- Evidence-backed trust cards for AI applications, models, datasets, evaluation benchmarks,
  and research repositories.
- GitHub Action and PyPI Trusted Publishing workflow.
