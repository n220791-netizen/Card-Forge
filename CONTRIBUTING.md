# Contributing

Thank you for improving CardForge.

## Development setup

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e .[dev]
python -m unittest discover -s tests
```

## Pull request checklist

- Add or update tests for behavior changes.
- Keep core commands offline and deterministic.
- Do not add mandatory runtime dependencies unless the benefit is substantial.
- Do not introduce secret storage in `cardforge.toml`.
- Update docs and examples when command behavior changes.
- Run `python -m unittest discover -s tests` before submitting.

## Rule design

Good CardForge lint rules should be:

- understandable from the error message;
- deterministic;
- configurable when teams may reasonably disagree;
- strict enough for release gates;
- practical for open-source maintainers.
