# CardForge 1.3.0 Build Report

## Package

- Distribution name: `cardforge-ai`
- Import package: `cardforge`
- CLI command: `cardforge`
- Python support: 3.11, 3.12, 3.13
- Runtime dependencies: Python standard library only

## Release automation

- GitHub workflow: `.github/workflows/publish.yml`
- Publishing method: PyPI Trusted Publishing through GitHub Actions OIDC
- PyPI environment name: `pypi`
- Publish trigger: pushing a tag matching `v*.*.*`
- Version guard: tag must match `[project].version` in `pyproject.toml`

## Verification performed

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m cardforge lint --root .
python3 -m pip wheel --no-deps --no-build-isolation --wheel-dir /tmp/cardforge-wheels-final .
python3 -m venv /tmp/cfcheck-final
/tmp/cfcheck-final/bin/python -m pip install --no-index --find-links /tmp/cardforge-wheels-final cardforge-ai
/tmp/cfcheck-final/bin/cardforge --version
/tmp/cfcheck-final/bin/cardforge lint --root .
```

## Result

- Unit tests: passed, 10 tests
- Self-lint: passed
- Wheel build: passed
- Clean virtualenv install from wheel: passed
- Installed CLI version: `cardforge 1.3.0`

## Publish command

After pushing the repository to GitHub and confirming PyPI Trusted Publishing is configured, publish by pushing the release tag:

```bash
git tag v1.3.0
git push origin v1.3.0
```

See `docs/PYPI_TRUSTED_PUBLISHING.md` for the full release steps.
