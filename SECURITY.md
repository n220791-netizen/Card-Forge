# Security Policy

## Reporting vulnerabilities

Please report suspected security issues privately through the project's security advisory process or by contacting the maintainers listed in the repository.

Do not open a public issue for vulnerabilities involving secret exposure, path traversal, dependency confusion, command injection, or private data leakage.

## Secrets policy

CardForge core commands do not require API keys.

Do not store secrets in:

- `cardforge.toml`
- generated Markdown cards
- generated GitHub workflow files
- examples or tests

Use environment variables or a dedicated secret manager for future optional integrations.

## Threat model

CardForge reads repository files and writes generated documentation. It does not execute project code during linting.

Primary risks:

- accidental disclosure of private model, dataset, or credential details in generated documentation;
- malicious repository files crafted to produce confusing lint output;
- accidental overwrites when `--force` is used;
- unsafe future AI integrations that send private repository contents to external APIs.

Mitigations:

- no external network calls in core commands;
- no command execution during lint;
- safe write behavior by default;
- explicit `--force` required for overwrites;
- placeholder detection to prevent incomplete trust docs from shipping.
