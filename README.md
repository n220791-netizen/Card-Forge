# CardForge

**AI project intelligence, trust documentation, and release-readiness checks for modern AI repositories.**

CardForge analyzes an AI codebase and generates evidence-backed Markdown files that explain what the project does, which AI systems it uses, what data it touches, what risks exist, and whether the repository is ready for release.

It is designed for AI applications, model repositories, datasets, evaluation suites, RAG systems, and agentic workflows.

```bash
pip install cardforge-ai
cardforge analyze
cardforge init --type ai-application --name "My AI Project" --yes
cardforge lint
```

---

## Why CardForge exists

Open-source AI repositories often look impressive but are difficult to trust.

A reviewer usually has to manually inspect the repository to answer basic questions:

- Which model providers are used?
- Is this using OpenAI, Azure OpenAI, Anthropic, Gemini, Ollama, Hugging Face, LangChain, LlamaIndex, or another framework?
- Does the project use RAG, vector search, tools, agents, or function calling?
- What data files or datasets are present?
- Are there evaluation tests?
- Are risks and limitations documented?
- Is there a release-readiness process?
- Can this be safely adopted by another developer?

CardForge reduces that manual review work by scanning the repository and generating documentation from real codebase evidence.

CardForge does **not** only generate templates. The core product is **AI codebase understanding**. Markdown files are simply the output.

---

## What CardForge does

CardForge performs deterministic offline static analysis and produces trust artifacts for AI projects.

It can:

- scan a repository for AI-related evidence
- detect model providers, frameworks, prompts, routes, datasets, tests, workflows, and deployment signals
- attach findings to source files and line numbers where possible
- generate AI project cards, model cards, dataset cards, evaluation cards, limitation notes, and CI workflows
- validate generated documentation in local development and CI
- export reports as Markdown, JSON, or SARIF
- help maintainers publish and enforce release-readiness standards

No AI API key is required.

No repository content is sent to an external service.

---

## Key features

| Feature | Description |
|---|---|
| Offline analysis | Reads local files only; no cloud calls required |
| Evidence-backed reports | Findings include source file and line references when possible |
| AI provider detection | Detects OpenAI, Azure OpenAI, Anthropic, Gemini, Ollama, Hugging Face, LangChain, LlamaIndex, Semantic Kernel, and related signals |
| RAG and agent detection | Detects vector stores, retrievers, embeddings, tools, agents, and function-calling patterns |
| Dataset discovery | Detects data-like files and extracts schema hints from common formats |
| Risk signals | Flags missing evaluations, missing tests, prompt-injection exposure, secret-like values, and incomplete release metadata |
| Trust cards | Generates `AI_PROJECT_CARD.md`, `MODEL_CARD.md`, `DATASET_CARD.md`, `EVAL_CARD.md`, and limitations docs |
| CI ready | Includes GitHub Actions workflows for pull-request validation |
| Package ready | Structured as a Python package with PyPI Trusted Publishing support |
| Zero runtime dependencies | Uses the Python standard library for core functionality |

---

## Installation

### From PyPI

```bash
python -m pip install cardforge-ai
```

Verify the CLI:

```bash
cardforge --version
```

Expected output:

```text
cardforge 1.3.0
```

### From source

```bash
https://github.com/rizardo-maker/Card-Forge.git
cd cardforge
python -m pip install .
cardforge --version
```

### Editable development install

```bash
python -m pip install -e .[dev]
```

---

## Quick start

Run CardForge inside an AI repository:

```bash
cd path/to/your-ai-project
cardforge analyze
```

Generate trust documentation:

```bash
cardforge init --type ai-application --name "My AI Project" --yes
```

Validate the generated files:

```bash
cardforge lint
```

View release-readiness status:

```bash
cardforge status
```

Get deterministic improvement suggestions:

```bash
cardforge suggest
```

---

## Example: using CardForge in an existing project

```bash
cd ~/Downloads/AI-Project

cardforge analyze --format markdown --output cardforge-analysis.md

cardforge init \
  --type ai-application \
  --name "AI-Project" \
  --yes

cardforge lint
cardforge status
```

If the generated files already exist and you want to regenerate them after code changes:

```bash
cardforge init --type ai-application --name "AI-Project" --yes --force
```

To generate generic files without repository analysis:

```bash
cardforge init --type ai-application --name "AI-Project" --yes --no-magic
```

---

## What CardForge generates

Depending on the project type and detected evidence, CardForge can create:

```text
cardforge.toml
AI_PROJECT_CARD.md
MODEL_CARD.md
DATASET_CARD.md
EVAL_CARD.md
docs/limitations.md
CITATION.cff
.github/workflows/cardforge.yml
```

### `AI_PROJECT_CARD.md`

Explains the complete AI system:

- project summary
- users
- capabilities
- inputs and outputs
- model/provider signals
- data sources
- risks
- human oversight
- deployment notes
- codebase analysis evidence

### `MODEL_CARD.md`

Explains model usage:

- detected or declared model names
- provider/source
- intended use
- out-of-scope use
- evaluation requirements
- limitations
- safety notes

### `DATASET_CARD.md`

Explains data sources:

- data files and schema hints
- dataset source
- intended use
- privacy and consent notes
- limitations
- citation requirements

### `EVAL_CARD.md`

Explains evaluation readiness:

- test or benchmark assets
- metrics
- baseline expectations
- known failure cases
- regression policy

### `docs/limitations.md`

Documents known limitations, static-analysis assumptions, and review requirements.

---

## How the analysis works

CardForge scans repository files and extracts signals from:

| Evidence area | Examples |
|---|---|
| Package metadata | `pyproject.toml`, `package.json` |
| Imports | `openai`, `anthropic`, `langchain`, `llama_index`, `transformers`, `semantic_kernel` |
| Model strings | `gpt-4o`, `gpt-4o-mini`, `claude-*`, `gemini-*`, deployment names |
| Environment variable names | `OPENAI_API_KEY`, `AZURE_OPENAI_ENDPOINT`, `ANTHROPIC_API_KEY` |
| Prompt signals | system prompts, instruction templates, prompt files |
| RAG signals | vector stores, retrievers, embeddings, FAISS, Chroma, Pinecone, Qdrant |
| Agent/tool signals | tool calls, function calling, agent executors, action handlers |
| Routes | FastAPI, Flask, Django, Express, and similar API surfaces |
| Data files | CSV, JSON, JSONL, Parquet, data directories, dataset paths |
| Evaluations | `evals/`, `benchmarks/`, test suites, golden datasets |
| Release signals | README, license, workflows, Docker files, lockfiles |
| Risk signals | missing evals, missing tests, placeholder docs, secret-like values |

Example analysis output:

```text
Project type: AI application
Evidence confidence: 86%
Release readiness: 72%

Detected:
- OpenAI provider signal in app/main.py:4
- FastAPI route POST /chat in app/main.py:18
- Prompt template signal in prompts/system.md:1
- CSV dataset schema in data/faq.csv:1
- Evaluation assets found in evals/regression_cases.jsonl

Risks:
- Evaluation card is missing baseline metrics
- Prompt-injection risk should be documented
- Human review policy is incomplete
```

---

## Project types

Use the project type that best matches the repository.

| Type | Use for |
|---|---|
| `ai-application` | AI assistant, chatbot, RAG app, API service, agent workflow, AI product |
| `model` | A standalone model, fine-tuned model, adapter, or model-serving repo |
| `dataset` | A dataset, data-preparation repo, labeling project, or data release |
| `evaluation-benchmark` | Benchmark suite, prompt evals, golden tests, regression cases |
| `research-repo` | Research code, experiments, notebooks, or reproducibility package |

---

## Command reference

### `cardforge analyze`

Scans a repository and prints detected evidence.

```bash
cardforge analyze
cardforge analyze --root .
cardforge analyze --format json --output cardforge-analysis.json
cardforge analyze --format markdown --output cardforge-analysis.md
```

Supported output formats:

```text
text
json
markdown
```

---

### `cardforge init`

Generates CardForge configuration and trust documentation.

```bash
cardforge init --type ai-application --name "Note Assistant" --yes
cardforge init --type model --name "Small Classifier" --model-name "distilbert-base" --yes
cardforge init --type dataset --name "Receipt OCR Dataset" --dataset-source "Local annotated images" --yes
```

Useful options:

| Option | Description |
|---|---|
| `--root` | Target repository root |
| `--type` | Project type |
| `--name` | Project name |
| `--description` | Short project description |
| `--license` | SPDX license identifier or license name |
| `--author` | Maintainer or author |
| `--repository-url` | Repository URL |
| `--model-name` | Model/provider name to place in generated cards |
| `--dataset-source` | Dataset/source description to place in generated cards |
| `--model` / `--no-model` | Include or exclude a model card |
| `--dataset` / `--no-dataset` | Include or exclude a dataset card |
| `--eval` / `--no-eval` | Include or exclude an evaluation card |
| `--github-action` / `--no-github-action` | Include or exclude CardForge workflow |
| `--magic` / `--no-magic` | Enable or disable repository-analysis drafting |
| `--yes` | Use defaults for missing answers |
| `--force` | Overwrite existing generated files |
| `--dry-run` | Show files that would be written |

---

### `cardforge lint`

Validates CardForge documentation and release-readiness requirements.

```bash
cardforge lint
cardforge lint --format json
cardforge lint --format sarif --output cardforge.sarif
cardforge lint --fail-on-warnings
```

Default checks include:

- valid `cardforge.toml`
- configured card files exist
- required Markdown headings exist
- required sections are not empty
- placeholder text such as `TODO`, `TBD`, `FIXME`, or `TO COMPLETE` is absent
- README exists
- license file exists
- GitHub workflow exists when enabled

---

### `cardforge status`

Shows a compact readiness summary.

```bash
cardforge status
cardforge status --format json
```

---

### `cardforge suggest`

Prints deterministic remediation guidance.

```bash
cardforge suggest
```

---

### `cardforge export`

Exports lint results as Markdown or JSON.

```bash
cardforge export --format markdown --output cardforge-report.md
cardforge export --format json --output cardforge-report.json
```

---

### `cardforge doctor`

Checks the local CardForge runtime and repository state.

```bash
cardforge doctor
```

---

### `cardforge schema`

Prints the JSON schema for `cardforge.toml`.

```bash
cardforge schema
```

---

## Configuration

CardForge uses a `cardforge.toml` file in the target repository.

Example:

```toml
[project]
name = "AI-Project"
type = "ai-application"
description = "An AI assistant project."
license = "Apache-2.0"
author = "Project Maintainer"
repository_url = "https://github.com/example/AI-Project"

[cards]
ai_project_card = "AI_PROJECT_CARD.md"
model_card = "MODEL_CARD.md"
eval_card = "EVAL_CARD.md"
limitations = "docs/limitations.md"

[requirements]
require_readme = true
require_license_file = true
fail_on_todos = true
require_non_empty_sections = true

[github]
action_enabled = true
```

---

## CI usage in target repositories

CardForge can generate a workflow at:

```text
.github/workflows/cardforge.yml
```

That workflow installs CardForge and runs:

```bash
cardforge lint --format text
```

A typical CI workflow is:

```yaml
name: CardForge

on:
  pull_request:
  push:
    branches: [main, master]

jobs:
  cardforge:
    runs-on: ubuntu-latest
    steps:
      - name: Check out repository
        uses: actions/checkout@v6

      - name: Set up Python
        uses: actions/setup-python@v6
        with:
          python-version: "3.13"

      - name: Install CardForge
        run: python -m pip install cardforge-ai

      - name: Run CardForge lint
        run: cardforge lint --format text
```

---

## Publishing this package to PyPI

This repository is already structured as a publishable Python package:

```text
src/cardforge/          Python package
pyproject.toml          package metadata and CLI entry point
.github/workflows/      CI and PyPI publishing workflows
docs/                   maintainer documentation
tests/                  unit tests
```

The package name is:

```text
cardforge-ai
```

The installed CLI command is:

```text
cardforge
```

### Trusted Publishing values

If you use PyPI Trusted Publishing, configure the PyPI publisher with:

| Field | Value |
|---|---|
| PyPI package name | `cardforge-ai` |
| GitHub owner | your GitHub username or organization |
| GitHub repository | your CardForge repository name |
| Workflow filename | `publish.yml` |
| Environment | `pypi` |

### Release command

After the project is pushed to GitHub and PyPI Trusted Publishing is connected:

```bash
git tag v1.3.0
git push origin v1.3.0
```

The publish workflow will test, build, validate, and publish the package to PyPI.

After release, users can install it with:

```bash
pip install cardforge-ai
```

---

## Development

Install development dependencies:

```bash
python -m pip install -e .[dev]
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

Run CardForge against itself:

```bash
cardforge analyze --root .
cardforge lint --root .
cardforge status --root .
```

Build package distributions:

```bash
python -m pip install --upgrade build twine
python -m build
python -m twine check dist/*
```

Install the local wheel:

```bash
python -m pip install dist/cardforge_ai-1.3.0-py3-none-any.whl
```

---

## Security and privacy model

CardForge is offline-first.

By default, CardForge:

- does not call AI providers
- does not require API keys
- does not upload source code
- does not transmit repository contents
- does not execute the target application
- records environment variable names but avoids exposing secret values
- redacts secret-like findings when reporting them

CardForge is a static-analysis and documentation-assistance tool. It does not prove that a project is legally compliant, safe for production, free from vulnerabilities, or free from bias. Maintainer review is still required.

Report security issues using the process in `SECURITY.md`.

---

## Design principles

- **Codebase understanding first.** Markdown generation is an output, not the core product.
- **Evidence over claims.** Findings should be tied to files, lines, and concrete repository signals.
- **Offline by default.** No cloud service should be required for core behavior.
- **CI-friendly.** The tool should work in local development, pull requests, and release workflows.
- **Reviewable output.** Generated docs should be easy for maintainers to edit and audit.
- **No hidden magic.** Analysis should be deterministic and explainable.

---

## Roadmap

Potential future improvements:

- richer AST-based Python and TypeScript analysis
- Mermaid architecture diagrams
- provider-specific policy checks
- plugin system for custom organization rules
- SBOM and dependency-risk integration
- richer SARIF/code-scanning output
- optional local LLM drafting through Ollama
- optional cloud LLM drafting with explicit user consent
- repository score history across releases

---

## License

CardForge is licensed under the Apache License 2.0. See `LICENSE` for details.

---

## Maintainer note

Before publishing under your own GitHub account, update these values in `pyproject.toml`:

```toml
[project.urls]
Homepage = "https://github.com/YOUR_USERNAME/cardforge"
Documentation = "https://github.com/YOUR_USERNAME/cardforge/tree/main/docs"
Issues = "https://github.com/YOUR_USERNAME/cardforge/issues"
Source = "https://github.com/YOUR_USERNAME/cardforge"
```

Also make sure the PyPI project name in `pyproject.toml` matches the PyPI package configured for Trusted Publishing.
