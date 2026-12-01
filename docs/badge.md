# Badges

`cardforge badge` renders a shields.io-compatible badge that links back to CardForge. It
is the built-in viral loop: every repository that adopts CardForge can carry a visible
badge, and the badge points future users to the tool.

## Quick use

Markdown snippet for your README:

```bash
cardforge badge --format markdown
```

```markdown
[![cardforge: verified](https://img.shields.io/badge/cardforge-verified-brightgreen)](https://github.com/rizardo-maker/Card-Forge)
```

Self-contained SVG, suitable for docs sites and social assets:

```bash
cardforge badge --format svg --output cardforge.svg
```

JSON payload with the SVG embedded, for tooling and caching:

```bash
cardforge badge --format json --output cardforge-badge.json
```

## Derive the badge from repository status

Point `--status` at a repository and the badge reflects `cardforge lint`:

```bash
cardforge badge --status --root path/to/repo --format markdown
cardforge badge --status --root path/to/repo --format svg --output badge.svg
```

- Lint passes → green `cardforge: verified`.
- Lint fails → red `cardforge: N issues`.

## Customization

| Option | Default | Description |
|---|---|---|
| `--label` | `cardforge` | Left segment. |
| `--message` | `verified` | Right segment. |
| `--color` | `brightgreen` | Any shields color name. |
| `--style` | `flat` | `flat`, `flat-square`, or `plastic`. |
| `--format` | `svg` | `svg`, `markdown`, or `json`. |
| `--url` | CardForge repo | Link target for Markdown badges. |
| `--output` | stdout | Write to a file. |

## CI usage

```yaml
- name: Generate readiness badge
  run: cardforge badge --status --root . --format svg --output assets/cardforge.svg
```
