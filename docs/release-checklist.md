# Release Checklist

Use this checklist before publishing CardForge or before using CardForge to publish another AI repository.

## Documentation

- README explains what the project does and who it is for.
- `cardforge.toml` contains real project metadata.
- Generated cards have been reviewed by a maintainer.
- Risk and limitation sections include concrete failure modes.
- Evaluation card includes metrics, baseline results, and release-blocking thresholds when applicable.
- Dataset card documents privacy, consent, licensing, and collection method where applicable.
- Model card documents source, versioning, intended use, and out-of-scope use.

## Repository hygiene

- LICENSE file exists.
- SECURITY.md exists.
- CONTRIBUTING.md exists.
- CI runs tests and `cardforge lint`.
- Releases include built wheel and source distribution.
- `twine check dist/*` passes.

## Reliability

- Evaluation data is versioned or reproducible.
- Regression thresholds are explicit.
- Known high-risk use cases require human review.
- Secrets are excluded from config and cards.
- Static scan output has been reviewed for incorrect inferred claims.
