# Example AI Application

This directory shows the kind of repository CardForge understands and initializes.

Run from this directory after installing CardForge:

```bash
cardforge init --preset ai-application --name "Example AI Application" --yes
cardforge lint
cardforge status
```

Or pick a more specific pack:

```bash
cardforge init --preset rag-app --name "Example RAG App" --yes
```

Add a readiness badge to the README:

```bash
cardforge badge --status --format markdown
```

The generated `cardforge.toml` is the release gate. Commit the generated cards and let the
bundled GitHub Action re-lint them on every pull request.
