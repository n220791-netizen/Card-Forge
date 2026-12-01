# Card Presets

A preset is a small JSON file that bundles a project type, a card selection, and a CI
preference. Presets make it trivial to start a repository with a coherent trust pack
instead of a blank canvas, and they are the easiest community contribution to CardForge.

## Built-in presets

Run `cardforge presets` to list them:

| Preset | Project type | Cards | CI gate |
|---|---|---|---|
| `ai-application` | `ai-application` | project, model, eval, limitations | yes |
| `rag-app` | `ai-application` | project, model, dataset, eval, limitations | yes |
| `agent-app` | `ai-application` | project, model, eval, limitations | yes |
| `embedding-index` | `ai-application` | project, model, dataset, limitations | yes |
| `fine-tune` | `model` | model, dataset, eval, limitations, citation | yes |
| `prompt-eval` | `evaluation-benchmark` | eval, dataset, limitations | yes |
| `model-release` | `model` | model, eval, limitations, citation | yes |
| `dataset-release` | `dataset` | dataset, limitations, citation | yes |
| `evaluation-benchmark` | `evaluation-benchmark` | eval, dataset, limitations | yes |
| `research-repo` | `research-repo` | project, citation, limitations | yes |
| `minimal` | `ai-application` | project, limitations | no |
| `ci-gated` | `ai-application` | project, model, dataset, eval, limitations, citation | yes |

## Use a preset

```bash
cardforge init --preset rag-app --name "Support Copilot" --yes
```

Explicit flags override the preset:

```bash
cardforge init --preset rag-app --no-dataset --no-github-action --yes
```

List presets as JSON for tooling:

```bash
cardforge presets --format json
```

## Preset schema

```json
{
  "name": "rag-app",
  "description": "RAG assistant pack: project, model, dataset, and evaluation cards.",
  "project_type": "ai-application",
  "cards": ["ai_project_card", "model_card", "dataset_card", "eval_card", "limitations"],
  "github_action": true
}
```

| Field | Required | Notes |
|---|---|---|
| `name` | yes | Unique, lowercase, hyphen-separated. |
| `description` | yes | One sentence shown in `cardforge presets`. |
| `project_type` | yes | `ai-application`, `model`, `dataset`, `evaluation-benchmark`, or `research-repo`. |
| `cards` | yes | Logical card names from `CARD_TEMPLATE_FILES`, excluding `github_workflow`. |
| `github_action` | no | Defaults to `true`. |

## Contribute a preset

1. Add a JSON file to [`src/cardforge/presets/`](../src/cardforge/presets/).
2. Run `cardforge presets` and `cardforge init --preset <name> --yes --root /tmp/try`.
3. Open a pull request with the `preset` label.

Or open the **Submit a card preset** issue form and a maintainer will land the JSON for you.

## Custom preset directories

Load presets from any directory:

```bash
cardforge presets --preset-dir ./my-presets
cardforge init --preset internal-rag --preset-dir ./my-presets --yes
```

This is useful for organization-specific packs that should not be bundled upstream.
