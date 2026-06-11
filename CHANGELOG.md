# Changelog

## 1.3.0

- Finalized GitHub Actions Trusted Publishing workflow for PyPI releases.
- Added release version guard to prevent publishing mismatched tags.
- Added PyPI deployment guide for maintainers.
- Removed generated distribution artifacts from the source zip; GitHub Actions builds clean artifacts during release.

## 1.2.0

Precision analysis release.

- Added file/line `EvidenceHit` records for providers, frameworks, models, environment variables, routes, prompts, retrieval/vector signals, tools, external calls, secrets, and data schemas.
- Added confidence and release-readiness scores to `cardforge analyze` output and generated cards.
- Added route/API surface detection for FastAPI-style decorators and common JavaScript server patterns.
- Added prompt, RAG/vector, and tool-calling signal extraction.
- Added CSV/JSON/JSONL schema hints for dataset cards.
- Added redacted secret-like finding detection so users can clean repositories before publishing.
- Added a generated **Codebase Analysis** section to `AI_PROJECT_CARD.md`.
- Added precision analyzer regression tests.

## 1.1.0

Magic drafting release.

- Added `cardforge analyze` for offline repository evidence scanning.
- Added evidence-backed `cardforge init` drafts that use README, package metadata, imports, dependencies, data paths, eval paths, tests, workflows, model strings, and environment variable names.
- Added `--magic` / `--no-magic` initialization mode.
- Reworked templates so generated cards contain useful reviewable content instead of blank placeholders.
- Added PyPI publishing documentation and Trusted Publishing workflow.
- Updated package metadata for modern `pyproject.toml` packaging.
- Added wheel and source-distribution build output.
- Added scanner tests for AI import detection.

## 1.0.0

Initial production-ready release.

- Offline CLI with `init`, `lint`, `status`, `suggest`, `export`, `doctor`, and `schema`.
- TOML configuration.
- Bundled card templates.
- Required-section validation.
- Placeholder and empty-section detection.
- Text, JSON, and SARIF output.
- Composite GitHub Action metadata.
- CI workflows and tests.
