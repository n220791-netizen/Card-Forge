# Configuration

CardForge uses `cardforge.toml`.

## Required tables

### `[project]`

Required fields:

- `name`
- `type`
- `description`
- `license`

Optional but recommended fields:

- `author`
- `repository_url`

### `[cards]`

Maps logical card names to file paths.

Supported logical cards:

- `ai_project_card`
- `model_card`
- `dataset_card`
- `eval_card`
- `limitations`
- `citation`

### `[requirements]`

Controls validation behavior.

```toml
[requirements]
require_readme = true
require_license_file = true
fail_on_todos = true
require_non_empty_sections = true
```

### `[requirements.required_sections.<card>]`

Defines required Markdown headings for each card.

```toml
[requirements.required_sections.model_card]
sections = ["Model Details", "Intended Use", "Limitations"]
```

### `[github]`

```toml
[github]
action_enabled = true
```

When `action_enabled` is true, CardForge warns if `.github/workflows/cardforge.yml` is missing.
