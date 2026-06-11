# Architecture

CardForge is intentionally deterministic and offline.

## Layers

```text
cli.py           argparse command surface
commands.py      command orchestration
initializer.py   repository initialization and file generation
evidence.py      static repository scanner
drafting.py      evidence-to-card drafting logic
config.py        TOML loading, writing, and shape validation
validator.py     lint rules and issue collection
formatters.py    text, JSON, and SARIF output
template_loader.py bundled template rendering
```

## Data flow

```text
cardforge analyze
  scan repository metadata and text files
  infer project metadata, stack, AI signals, data paths, eval paths, risks
  emit text/json/markdown report

cardforge init
  detect repository root
  run evidence scanner unless --no-magic is set
  collect options/prompts
  choose cards based on project type and evidence
  draft cards from evidence
  write cardforge.toml and cards safely

cardforge lint
  load cardforge.toml
  read configured cards
  validate repository files
  validate required sections
  detect placeholders and empty sections
  emit text/json/sarif
```

## Static scanner boundaries

CardForge does not execute target project code. It scans package metadata, README content, dependencies, selected source text, data-like paths, workflows, and environment variable names.

It can suggest likely risks and documentation needs, but maintainers must verify every generated claim.

## No API keys

Core commands do not call LLMs or external services. This keeps behavior reproducible in CI and safe for private repositories.
