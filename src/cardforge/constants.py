from __future__ import annotations

CANONICAL_CONFIG = "cardforge.toml"
SUPPORTED_CONFIG_FILES = (CANONICAL_CONFIG,)

PROJECT_TYPES = {
    "ai-application": "AI application or agentic system",
    "model": "Standalone model repository",
    "dataset": "Dataset repository",
    "evaluation-benchmark": "Evaluation benchmark or test suite",
    "research-repo": "Research/code repository with AI artifacts",
}

CARD_TEMPLATE_FILES = {
    "ai_project_card": "AI_PROJECT_CARD.md.tmpl",
    "model_card": "MODEL_CARD.md.tmpl",
    "dataset_card": "DATASET_CARD.md.tmpl",
    "eval_card": "EVAL_CARD.md.tmpl",
    "limitations": "limitations.md.tmpl",
    "citation": "CITATION.cff.tmpl",
    "github_workflow": "cardforge.yml.tmpl",
}

DEFAULT_CARD_PATHS = {
    "ai_project_card": "AI_PROJECT_CARD.md",
    "model_card": "MODEL_CARD.md",
    "dataset_card": "DATASET_CARD.md",
    "eval_card": "EVAL_CARD.md",
    "limitations": "docs/limitations.md",
    "citation": "CITATION.cff",
    "github_workflow": ".github/workflows/cardforge.yml",
}

PROJECT_TYPE_DEFAULT_CARDS = {
    "ai-application": ["ai_project_card", "model_card", "eval_card", "limitations"],
    "model": ["model_card", "eval_card", "limitations"],
    "dataset": ["dataset_card", "limitations"],
    "evaluation-benchmark": ["eval_card", "dataset_card", "limitations"],
    "research-repo": ["ai_project_card", "citation", "limitations"],
}

DEFAULT_REQUIRED_SECTIONS = {
    "ai_project_card": [
        "Project Summary",
        "Users",
        "Codebase Analysis",
        "AI Capabilities",
        "Inputs",
        "Outputs",
        "Data Sources",
        "Reliability Strategy",
        "Risks and Limitations",
        "Human Oversight",
        "Deployment Notes",
        "Maintenance",
    ],
    "model_card": [
        "Model Details",
        "Intended Use",
        "Out-of-Scope Use",
        "Model Source",
        "Training Data",
        "Evaluation",
        "Limitations",
        "Ethical and Safety Notes",
        "Versioning",
        "Citation",
    ],
    "dataset_card": [
        "Dataset Details",
        "Dataset Description",
        "Collection Method",
        "Data Fields",
        "Intended Use",
        "Limitations",
        "Privacy and Consent",
        "License",
        "Citation",
    ],
    "eval_card": [
        "Evaluation Purpose",
        "Test Data or Cases",
        "Metrics",
        "Baseline Results",
        "Failure Cases",
        "Regression Policy",
        "Review Cadence",
    ],
    "limitations": [
        "Known Limitations",
        "Reliability Boundaries",
        "Human Review",
        "Security and Privacy Risks",
        "Future Work",
    ],
}

PLACEHOLDER_PATTERNS = (
    "TODO",
    "TBD",
    "FIXME",
    "FILL ME",
    "TO COMPLETE",
    "NOT PROVIDED",
    "<INSERT",
    "<FILL",
)

KNOWN_LICENSE_FILES = ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "NOTICE")
README_FILES = ("README.md", "README.rst", "README.txt", "README")
