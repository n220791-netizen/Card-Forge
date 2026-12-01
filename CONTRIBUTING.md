# Contributing to CardForge

Thanks for helping make AI repositories easier to trust. CardForge is offline-first,
deterministic, typed, and dependency-free at runtime. Contributions that preserve those
properties are the most welcome.

## 5-minute setup

```bash
git clone https://github.com/rizardo-maker/Card-Forge.git
cd Card-Forge
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .[dev]
python -m unittest discover -s tests -v
```

Or open the repository in GitHub Codespaces — the bundled `.devcontainer` installs the
development dependencies and enables the test runner automatically.

## What to work on

- **`good first issue`** — small, well-scoped fixes and documentation improvements.
- **`preset`** — add a community card preset (see below). This is the fastest way to
  become a named contributor.
- **`bug` / `enhancement`** — detector accuracy, lint rules, output formats, CLI ergonomics.
- **Docs and examples** — command reference, architecture notes, generated-card examples.

## Add a preset in 5 minutes

Presets are JSON files in [`src/cardforge/presets/`](src/cardforge/presets/). Each file
bundles a project type, a card selection, and a CI preference:

```json
{
  "name": "rag-app",
  "description": "RAG assistant pack: project, model, dataset, and evaluation cards.",
  "project_type": "ai-application",
  "cards": ["ai_project_card", "model_card", "dataset_card", "eval_card", "limitations"],
  "github_action": true
}
```

Rules:

- `name` must be unique, lowercase, and hyphen-separated.
- `project_type` must be one of `ai-application`, `model`, `dataset`,
  `evaluation-benchmark`, `research-repo`.
- `cards` must use logical card names from `cardforge.constants.CARD_TEMPLATE_FILES`.
  Do not list `github_workflow`; use `github_action` instead.
- Verify it:

```bash
cardforge presets
cardforge init --preset rag-app --preset-dir src/cardforge/presets --yes --root /tmp/try
```

See [`docs/presets.md`](docs/presets.md) for the full guide.

## Development rules

- Keep core commands offline and deterministic. No network calls, no hidden API keys.
- Keep the runtime dependency list empty. Development tools belong in `[dev]`.
- Add or update tests for every behavior change.
- Run the quality gates before opening a pull request:

```bash
python -m unittest discover -s tests -v
ruff check .
ruff format --check .
mypy src/cardforge
cardforge lint --root .
```

- Do not store secrets in `cardforge.toml`, cards, examples, or tests.
- Update `docs/` and `examples/` when command behavior changes.
- Update `CHANGELOG.md` for user-visible changes.

## Lint rule design

Good CardForge lint rules are:

- understandable from the error message alone;
- deterministic across machines;
- configurable where teams may reasonably disagree;
- strict enough to be useful as a release gate;
- practical for small open-source maintainers.

## Review process

1. Open a pull request with the template filled in.
2. CI runs tests on Python 3.11, 3.12, and 3.13, plus `ruff`, `mypy`, and `cardforge lint`.
3. A maintainer reviews for scope, privacy, determinism, and documentation.
4. Most merged contributions are credited in the release notes and contributors section.

## Code of conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md). Report
unacceptable behavior privately to the maintainers described in [SECURITY.md](SECURITY.md).
