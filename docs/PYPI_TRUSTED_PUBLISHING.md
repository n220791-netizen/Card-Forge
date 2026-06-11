# Publishing CardForge to PyPI with GitHub Actions

CardForge is configured for PyPI Trusted Publishing through `.github/workflows/publish.yml`.

## Required PyPI trusted publisher values

The values on PyPI must match the repository and workflow exactly.

| PyPI field | Value |
|---|---|
| PyPI package name | `cardforge-ai` |
| GitHub repository owner | Your GitHub username or organization |
| GitHub repository name | Your repository name |
| Workflow filename | `publish.yml` |
| GitHub environment | `pypi` |

If you configured a different package name on PyPI, update both:

1. `pyproject.toml` -> `[project].name`
2. `.github/workflows/publish.yml` -> `environment.url`

## First GitHub upload

```bash
git init
git add .
git commit -m "Initial CardForge release"
git branch -M main
git remote add origin https://github.com/<owner>/<repo>.git
git push -u origin main
```

The first push runs CI only. It does not publish to PyPI.

## Publish to PyPI

Publishing is triggered only by a version tag. The tag must match the version in `pyproject.toml`.

For version `1.3.0`:

```bash
git tag v1.3.0
git push origin v1.3.0
```

The workflow will:

1. run tests on Python 3.11, 3.12, and 3.13
2. run CardForge CLI smoke checks
3. verify the tag matches `pyproject.toml`
4. build the wheel and source distribution
5. validate the artifacts with Twine
6. publish to PyPI through Trusted Publishing

## No PyPI secret required

Do not add `PYPI_API_TOKEN` if you use Trusted Publishing. The workflow uses GitHub's OIDC identity token and PyPI mints a short-lived upload token during the publish job.

## Install after publishing

```bash
python3 -m pip install cardforge-ai
cardforge --version
```

## Common failures

### Trusted publisher mismatch

Check that PyPI uses the same owner, repository, workflow filename, and environment name as the workflow.

### Version already exists

PyPI does not allow overwriting an existing distribution version. Bump the version in `pyproject.toml`, commit it, tag the same version, and push the tag.

### Tag mismatch

If the workflow says the tag does not match `pyproject.toml`, either change the tag or update the project version.
