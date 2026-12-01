# Architecture

CardForge is intentionally deterministic and offline. It is a single Python package with a
thin CLI, a static scanner, a drafting layer, and a validator. There are no mandatory
runtime dependencies.

## Layers

```text
cli.py             argparse command surface
commands.py        command orchestration and output
badges.py          SVG / Markdown / JSON badge rendering
presets.py         bundled and local preset loading
initializer.py     repository initialization and file generation
evidence.py        static repository scanner
drafting.py        evidence-to-card drafting logic
config.py          TOML loading, writing, and shape validation
validator.py       lint rules and issue collection
formatters.py      text, JSON, and SARIF output
template_loader.py bundled template rendering
```

## Data flow

When CardForge scans a repository, it reads metadata and text files once, accumulates typed
evidence, and then renders cards or lint results from that single snapshot.

```mermaid
flowchart TD
    A[cardforge analyze / init] --> B[evidence.analyze_repository]
    B --> C[package metadata + README]
    B --> D[imports + model strings]
    B --> E[env vars + redacted secrets]
    B --> F[routes + external calls]
    B --> G[data files + schema hints]
    B --> H[tests + evals + workflows]
    C & D & E & F & G & H --> I[RepoEvidence snapshot]
    I --> J[init: drafting.build_draft_context]
    I --> K[analyze: text / JSON / Markdown]
    J --> L[bundled templates]
    L --> M[AI_PROJECT_CARD / MODEL_CARD / DATASET_CARD / EVAL_CARD / limitations / CITATION]
    M --> N[cardforge.toml]
    N --> O[lint: validator.collect_issues]
    O --> P[text / JSON / SARIF + exit code]
    O --> Q[badge: --status derives SVG / Markdown]
    R[presets JSON] --> A
```

## Command paths

```text
cardforge analyze
  scan repository metadata and text files
  infer project metadata, stack, AI signals, data paths, eval paths, risks
  emit text/json/markdown report

cardforge init
  load a preset when --preset is set
  detect repository root
  run evidence scanner unless --no-magic is set
  collect options/prompts
  choose cards based on preset, project type, and evidence
  draft cards from evidence
  write cardforge.toml and cards safely

cardforge lint
  load cardforge.toml
  read configured cards
  validate repository files
  validate required sections
  detect placeholders and empty sections
  emit text/json/sarif

cardforge badge
  render a static SVG/Markdown/JSON badge
  or derive a readiness badge from cardforge lint with --status

cardforge presets
  list bundled or local JSON card packs
```

## Static scanner boundaries

CardForge does not execute target project code. It scans package metadata, README content,
dependencies, selected source text, data-like paths, workflows, and environment variable
names. Findings are redacted and tied to file and line where possible.

It can suggest likely risks and documentation needs, but maintainers must verify every
generated claim. The scanner deliberately excludes its own signature tables when it
analyzes the CardForge repository, to avoid self-referential false positives.

## No API keys

Core commands do not call LLMs or external services. This keeps behavior reproducible in CI
and safe for private repositories.
