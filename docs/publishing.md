# Publishing CardForge to PyPI

CardForge is structured as a publishable Python package.

## Package identity

The PyPI distribution name is configured in `pyproject.toml`:

```toml
[project]
name = "cardforge-ai"
```

Users install the published package with:

```bash
python3 -m pip install cardforge-ai
```

The terminal command is configured in `pyproject.toml`:

```toml
[project.scripts]
cardforge = "cardforge.cli:main"
```

So users run:

```bash
cardforge --version
```

## Local release build

```bash
python3 -m pip install --upgrade pip build twine
python3 -m build
python3 -m twine check dist/*
```

Expected artifacts:

```text
dist/cardforge_ai-<version>-py3-none-any.whl
dist/cardforge_ai-<version>.tar.gz
```

## GitHub Actions publishing

The repository includes:

```text
.github/workflows/publish.yml
```

This workflow is configured for PyPI Trusted Publishing. It does not require `PYPI_API_TOKEN` or any PyPI secret in GitHub.

The workflow publishes to PyPI only when a version tag is pushed:

```bash
git tag v1.4.0
git push origin v1.4.0
```

The tag must match the version in `pyproject.toml`.

For the exact PyPI trusted publisher values and first-release commands, see:

```text
docs/PYPI_TRUSTED_PUBLISHING.md
```

## Package name availability

If `cardforge-ai` is not the PyPI package name you registered, update:

1. `pyproject.toml` -> `[project].name`
2. `.github/workflows/publish.yml` -> `environment.url`
3. README installation command examples

The import package and CLI command can still remain `cardforge`.
