<div align="center">

<img src="assets/logo.svg" alt="CardForge logo" width="104"/>

# CardForge

**Offline AI codebase intelligence → evidence-backed trust cards and a release gate your CI can enforce.**

[![PyPI](https://img.shields.io/pypi/v/cardforge-ai)](https://pypi.org/project/cardforge-ai/)
[![License](https://img.shields.io/github/license/rizardo-maker/Card-Forge)](LICENSE)
[![Python](https://img.shields.io/pypi/pyversions/cardforge-ai)](https://pypi.org/project/cardforge-ai/)
[![CI](https://github.com/rizardo-maker/Card-Forge/actions/workflows/ci.yml/badge.svg)](https://github.com/rizardo-maker/Card-Forge/actions/workflows/ci.yml)
[![Runtime deps](https://img.shields.io/badge/runtime%20deps-0-success)](#)
[![Presets](https://img.shields.io/badge/presets-12-8b5cf6)](#presets)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](#contributing)

[![cardforge: verified](https://img.shields.io/badge/cardforge-verified-brightgreen)](https://github.com/rizardo-maker/Card-Forge)
[![Open in Codespaces](https://img.shields.io/badge/Codespaces-open-161b22?logo=github)](https://github.com/codespaces/new?repo=rizardo-maker/Card-Forge)

[Quickstart](#-quickstart) · [Why CardForge](#-why-cardforge) · [Features](#-features) · [Presets](#-presets) · [GitHub Action](#-github-action) · [Architecture](#-architecture) · [Contributing](#-contributing)

</div>

---

## What it is

CardForge reads an AI repository — imports, model strings, routes, prompts, datasets, evals,
workflows, secrets — and writes **trust documentation that is actually true**, with
`file:line` evidence for every claim. Then it lints that documentation in CI, so reviewers
can tell in one glance whether an AI project is safe to adopt.

It is **offline, deterministic, and dependency-free**. No API key. No cloud call. Your code
never leaves your machine.

```bash
pip install cardforge-ai
cd your-ai-project
cardforge init --preset rag-app --yes
cardforge lint
```

![CardForge terminal demo](assets/demo.svg)

## 🚀 Quickstart

**30 seconds, zero config:**

```bash
# 1. Install
python -m pip install cardforge-ai

# 2. Scan any AI repository (offline)
cardforge analyze --root .

# 3. Generate evidence-backed trust cards + CI gate
cardforge init --preset rag-app --name "My AI Project" --yes

# 4. Validate
cardforge lint

# 5. Drop a readiness badge in your README
cardforge badge --status --format markdown
```

Optional one-click cloud environment:

```bash
# GitHub Codespaces: the repo is pre-configured by .devcontainer
# Or build and run the bundled container locally:
docker build -t cardforge .
docker run --rm -v "$PWD:/workspace" cardforge analyze --root /workspace
```

## 💡 Why CardForge?

Open-source AI repositories look impressive and are hard to trust. Reviewers manually dig
through `package.json`, imports, routes, prompts, and datasets to answer basic questions.
CardForge automates that review from real evidence.

| The old way | The CardForge way |
|---|---|
| Manually read dependencies, imports, routes, prompts, datasets | `cardforge analyze` scans and cites `file:line` evidence |
| Copy-paste a model-card template and hope it is accurate | `cardforge init` drafts cards from the actual repository |
| Reviewers guess whether the project is safe to adopt | `cardforge lint` enforces sections, placeholders, license, README, CI |
| Trust docs rot the moment the code changes | A GitHub Action re-lints every PR; a badge shows live status |
| No record of providers, models, data, tools, or routes | Every card lists detected signals, risks, and human-review needs |

## ✨ Features

| | |
|---|---|
| **🔍 Evidence-backed analysis** | Detects OpenAI, Azure, Anthropic, Gemini, Ollama, Hugging Face, LangChain, LlamaIndex, Semantic Kernel, LiteLLM, Cohere, Groq, Mistral, and vector stores — each with `file:line` references. |
| **🃏 Trust cards that stay honest** | `AI_PROJECT_CARD.md`, `MODEL_CARD.md`, `DATASET_CARD.md`, `EVAL_CARD.md`, `docs/limitations.md`, and `CITATION.cff`, drafted from the repo instead of boilerplate. |
| **🚦 Release gate** | `cardforge lint` checks config, required headings, empty sections, placeholders, README, license, and workflow. Emits text, JSON, or SARIF. |
| **🎛️ 12 curated presets** | `rag-app`, `agent-app`, `embedding-index`, `fine-tune`, `prompt-eval`, `model-release`, `dataset-release`, `evaluation-benchmark`, `research-repo`, `minimal`, `ci-gated`, `ai-application`. Never start from a blank canvas. |
| **🏷️ Built-in viral loop** | `cardforge badge` renders a shields.io SVG, Markdown snippet, or JSON payload. `--status` derives it from lint. |
| **📦 Export everywhere** | Markdown, JSON, SARIF, and a self-contained HTML readiness report; SVG/Markdown/JSON badges for docs and social assets. |
| **🔒 Offline & private** | Zero runtime dependencies. No network calls. Secrets are redacted, never printed. |
| **🧩 Extensible** | Add a JSON preset in one file. Bundle custom presets with `--preset-dir`. |

## 🗂️ What it generates

```text
cardforge.toml                 # release-readiness configuration
AI_PROJECT_CARD.md             # summary, users, capabilities, inputs/outputs, risks
MODEL_CARD.md                  # intended use, out-of-scope, evaluation, limitations
DATASET_CARD.md                # fields, collection, privacy, license, citation
EVAL_CARD.md                   # metrics, baselines, failure cases, regression policy
docs/limitations.md            # risk register and reliability boundaries
CITATION.cff                   # citation metadata
.github/workflows/cardforge.yml # CI gate
```

Every card carries a **Repository Evidence** section with the scan snapshot and confidence
scores, so readers can see exactly what the tool did and did not know.

## 🎛️ Presets

```bash
cardforge presets
#   ai-application         project, model, eval, limitations
#   rag-app                project, model, dataset, eval, limitations
#   agent-app              project, model, eval, limitations
#   embedding-index        project, model, dataset, limitations
#   fine-tune              model, dataset, eval, limitations, citation
#   prompt-eval            eval, dataset, limitations
#   model-release          model, eval, limitations, citation
#   dataset-release        dataset, limitations, citation
#   evaluation-benchmark   eval, dataset, limitations
#   research-repo          project, citation, limitations
#   minimal                project, limitations
#   ci-gated               every card + strict CI

cardforge init --preset rag-app --yes
```

Contribute your own pack in one JSON file — see [docs/presets.md](docs/presets.md).

## ⚙️ GitHub Action

Keep the gate green on every pull request:

```yaml
- uses: rizardo-maker/Card-Forge@main
  with:
    config: cardforge.toml
    format: text
```

The composite action installs CardForge and runs `cardforge lint`. A ready-made workflow is
generated by `cardforge init`.

## 🏷️ Badge

```markdown
[![cardforge: verified](https://img.shields.io/badge/cardforge-verified-brightgreen)](https://github.com/rizardo-maker/Card-Forge)
```

```bash
cardforge badge --status --root . --format markdown
cardforge badge --format svg --output cardforge.svg
cardforge badge --format json --output cardforge-badge.json
```

`--status` turns your README badge into a live readiness signal: green `verified` when lint
passes, red `N issues` when it fails.

## 🏗️ Architecture

```mermaid
flowchart TD
    A[cardforge init / analyze] --> B[evidence scanner]
    B --> C[package metadata + README]
    B --> D[imports + model strings]
    B --> E[env vars + redacted secrets]
    B --> F[routes + external calls]
    B --> G[data files + schema hints]
    B --> H[tests + evals + workflows]
    C & D & E & F & G & H --> I[RepoEvidence snapshot]
    I --> J[drafting context]
    I --> K[text / JSON / Markdown report]
    J --> L[bundled templates]
    L --> M[trust cards + CITATION.cff]
    M --> N[cardforge.toml]
    N --> O[lint rules]
    O --> P[text / JSON / SARIF + exit code]
    O --> Q[status badge]
    R[presets JSON] --> A
```

Layered, deterministic, and dependency-free:

```text
cli.py            argparse surface
commands.py       orchestration
badges.py         SVG / Markdown / JSON badges
presets.py        bundled + local preset loading
initializer.py    card generation
evidence.py       static scanner
drafting.py       evidence → prose
config.py         TOML load/validate
validator.py      lint rules
formatters.py     text / JSON / SARIF
```

See [docs/architecture.md](docs/architecture.md).

## 📚 Commands

| Command | Purpose |
|---|---|
| `cardforge analyze` | Scan a repository; print, JSON, or Markdown evidence |
| `cardforge init` | Generate cards, `cardforge.toml`, and a CI workflow |
| `cardforge lint` | Validate cards and release readiness |
| `cardforge status` | Compact readiness summary |
| `cardforge suggest` | Deterministic remediation guidance |
| `cardforge export` | Markdown or JSON lint report |
| `cardforge badge` | SVG / Markdown / JSON badge, optionally derived from lint |
| `cardforge presets` | List bundled or local presets |
| `cardforge doctor` | Runtime health check |
| `cardforge schema` | JSON schema for `cardforge.toml` |

Full reference: [docs/commands.md](docs/commands.md) · Configuration:
[docs/configuration.md](docs/configuration.md)

## 🔒 Security & privacy

- Core commands make **no network calls** and require **no API keys**.
- Secret-like values are detected and **redacted** before they reach any report.
- `--force` is required to overwrite generated files.
- Static analysis only; CardForge never executes your project code.

See [SECURITY.md](SECURITY.md).

## 🗺️ Roadmap

- Richer AST-based Python and TypeScript analysis
- Provider-specific policy packs and organization rules
- SBOM / dependency-risk integration
- Repository score history across releases
- Optional local LLM drafting through Ollama (explicit opt-in)

Have a better idea? [Open an issue](https://github.com/rizardo-maker/Card-Forge/issues/new/choose).

## 🤝 Contributing

CardForge is a community project. The fastest way to become a named contributor is to add
a **card preset** — a single JSON file:

```bash
cardforge init --preset your-preset --preset-dir ./my-presets --yes --root /tmp/try
```

Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [5-minute preset guide](docs/presets.md).
Check the [`good first issue`](https://github.com/rizardo-maker/Card-Forge/labels/good%20first%20issue)
and [`preset`](https://github.com/rizardo-maker/Card-Forge/labels/preset) labels.

### Contributors

<a href="https://github.com/rizardo-maker/Card-Forge/graphs/contributors">
  <img src="https://contrib.rocks/image?repo=rizardo-maker/Card-Forge" alt="CardForge contributors" />
</a>

## 📄 License & citation

CardForge is licensed under the [Apache License 2.0](LICENSE).

```bibtex
@software{cardforge,
  title = {CardForge},
  author = {CardForge Maintainers},
  url = {https://github.com/rizardo-maker/Card-Forge},
  license = {Apache-2.0}
}
```

<div align="center">

⭐ Star the repo if you believe AI repositories should be auditable by default.

`pip install cardforge-ai` · `cardforge init --preset rag-app --yes` · `cardforge lint`

</div>
