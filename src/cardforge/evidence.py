from __future__ import annotations

import csv
import json
import re
import tomllib
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "node_modules",
    "dist",
    "build",
    "target",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".tox",
    ".idea",
    ".vscode",
    ".next",
    ".turbo",
    "coverage",
    ".coverage",
    "htmlcov",
}

TEXT_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".go",
    ".rs",
    ".rb",
    ".php",
    ".cs",
    ".kt",
    ".swift",
    ".md",
    ".mdx",
    ".rst",
    ".txt",
    ".toml",
    ".yaml",
    ".yml",
    ".json",
    ".ini",
    ".cfg",
    ".env",
    ".sample",
    ".example",
    ".sh",
    ".bash",
    ".ps1",
    ".dockerfile",
}

SOURCE_EXTENSIONS = {
    ".py",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".java",
    ".go",
    ".rs",
    ".rb",
    ".php",
    ".cs",
    ".kt",
    ".swift",
}

DATA_EXTENSIONS = {
    ".csv",
    ".tsv",
    ".jsonl",
    ".parquet",
    ".arrow",
    ".feather",
    ".sqlite",
    ".db",
    ".ndjson",
}
DOC_EXTENSIONS = {".md", ".mdx", ".rst", ".txt", ".ipynb"}
CONFIG_NAMES = {
    "pyproject.toml",
    "package.json",
    "requirements.txt",
    "poetry.lock",
    "uv.lock",
    "pdm.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "Dockerfile",
    "docker-compose.yml",
    "compose.yml",
    ".env.example",
    ".env.sample",
    ".env.template",
    "Makefile",
}
LOCK_NAMES = {
    "poetry.lock",
    "uv.lock",
    "pdm.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
}

AI_DEPENDENCY_MARKERS: dict[str, tuple[str, ...]] = {
    "OpenAI": ("openai", "@openai/openai"),
    "Azure OpenAI / Azure AI": (
        "azure-ai",
        "azure-identity",
        "azure-openai",
        "azure.ai",
        "azure.identity",
        "@azure/openai",
        "@azure/identity",
    ),
    "Anthropic": ("anthropic", "@anthropic-ai/sdk"),
    "Google Gemini / Vertex AI": (
        "google-generativeai",
        "google-genai",
        "vertexai",
        "google-cloud-aiplatform",
        "@google/generative-ai",
    ),
    "Ollama": ("ollama",),
    "Hugging Face": (
        "transformers",
        "sentence-transformers",
        "datasets",
        "huggingface-hub",
        "@huggingface",
    ),
    "LangChain": ("langchain", "@langchain"),
    "LlamaIndex": ("llama-index", "llama_index"),
    "Semantic Kernel": ("semantic-kernel", "semantic_kernel"),
    "LiteLLM": ("litellm",),
    "Cohere": ("cohere",),
    "Groq": ("groq",),
    "Mistral": ("mistralai", "mistral"),
    "Vector search": ("faiss", "chromadb", "pinecone", "qdrant", "milvus", "weaviate", "lancedb"),
}

FRAMEWORK_MARKERS: dict[str, tuple[str, ...]] = {
    "FastAPI": ("fastapi",),
    "Flask": ("flask",),
    "Django": ("django",),
    "Streamlit": ("streamlit",),
    "Gradio": ("gradio",),
    "Chainlit": ("chainlit",),
    "Typer": ("typer",),
    "Click": ("click",),
    "React": ("react", "vite", "next"),
    "Node.js API": ("express", "nestjs", "koa", "fastify"),
    "PyTorch": ("torch", "pytorch"),
    "TensorFlow": ("tensorflow", "keras"),
    "scikit-learn": ("scikit-learn", "sklearn"),
}

PROVIDER_IMPORTS: dict[str, tuple[str, ...]] = {
    "OpenAI": ("openai",),
    "Azure OpenAI / Azure AI": (
        "azure.ai",
        "azure.identity",
        "azure.openai",
        "@azure/openai",
        "@azure/identity",
    ),
    "Anthropic": ("anthropic", "@anthropic-ai/sdk"),
    "Google Gemini / Vertex AI": (
        "google.generativeai",
        "google.genai",
        "vertexai",
        "google.cloud.aiplatform",
        "@google/generative-ai",
    ),
    "Ollama": ("ollama",),
    "Hugging Face": ("transformers", "sentence_transformers", "datasets", "huggingface_hub"),
    "LangChain": ("langchain", "@langchain"),
    "LlamaIndex": ("llama_index", "llama-index"),
    "Semantic Kernel": ("semantic_kernel", "semantic-kernel"),
    "LiteLLM": ("litellm",),
    "Cohere": ("cohere",),
    "Groq": ("groq",),
    "Mistral": ("mistralai", "mistral"),
    "Vector search": ("faiss", "chromadb", "pinecone", "qdrant", "milvus", "weaviate", "lancedb"),
}

FRAMEWORK_IMPORTS: dict[str, tuple[str, ...]] = {
    "FastAPI": ("fastapi",),
    "Flask": ("flask",),
    "Django": ("django",),
    "Streamlit": ("streamlit",),
    "Gradio": ("gradio",),
    "Chainlit": ("chainlit",),
    "Typer": ("typer",),
    "Click": ("click",),
    "React": ("react", "next", "vite"),
    "Node.js API": ("express", "nestjs", "koa", "fastify"),
    "PyTorch": ("torch",),
    "TensorFlow": ("tensorflow", "keras"),
    "scikit-learn": ("sklearn", "scikit-learn"),
}

MODEL_NAME_RE = re.compile(
    r"(?i)(?:\bmodel(?:_name|name)?\b|\bmodelName\b|\bdeployment(?:_name)?\b|\bengine\b|\bazure_deployment\b|\bOPENAI_MODEL\b|\bLLM_MODEL\b)\s*[:=]\s*[\"']([^\"']{2,120})[\"']"
)
JSON_MODEL_RE = re.compile(
    r"(?i)[\"'](?:model|model_name|modelName|deployment|engine)[\"']\s*:\s*[\"']([^\"']{2,120})[\"']"
)
YAML_MODEL_RE = re.compile(
    r"(?i)^\s*(?:model|model_name|deployment|engine)\s*:\s*([A-Za-z0-9_.:/@-]{2,120})\s*$"
)
PY_ENV_RE = re.compile(
    r"(?:os\.getenv|os\.environ\.get|os\.environ\[)\s*\(?\s*[\"']([A-Z0-9_]{3,100})[\"']"
)
JS_ENV_RE = re.compile(r"process\.env(?:\.([A-Z0-9_]{3,100})|\[[\"']([A-Z0-9_]{3,100})[\"']\])")
DENO_ENV_RE = re.compile(r"Deno\.env\.get\([\"']([A-Z0-9_]{3,100})[\"']\)")
VITE_ENV_RE = re.compile(r"import\.meta\.env\.([A-Z0-9_]{3,100})")
DOTENV_RE = re.compile(r"^\s*([A-Z][A-Z0-9_]{2,100})\s*=\s*(.*)$")
PY_IMPORT_RE = re.compile(
    r"^\s*(?:from\s+([a-zA-Z_][\w.]*)\s+import|import\s+([a-zA-Z_][\w.]*))", re.MULTILINE
)
JS_IMPORT_RE = re.compile(r"(?:from\s+[\"']|require\(|import\s*\(\s*[\"'])([^\"')]+)")
PY_ROUTE_RE = re.compile(
    r"^\s*@(?:app|router|api|blueprint)\.(get|post|put|patch|delete|websocket|route)\(\s*[\"']([^\"']+)[\"']",
    re.IGNORECASE,
)
JS_ROUTE_RE = re.compile(
    r"\b(?:app|router|server)\.(get|post|put|patch|delete|use)\(\s*[\"']([^\"']+)[\"']",
    re.IGNORECASE,
)
FETCH_RE = re.compile(
    r"\b(?:fetch|axios\.(?:get|post|put|patch|delete)|requests\.(?:get|post|put|patch|delete))\(\s*[\"'](https?://[^\"']+|/[^\"']*)[\"']"
)
SECRET_ASSIGN_RE = re.compile(
    r"(?i)\b([A-Z0-9_]*(?:API[_-]?KEY|TOKEN|SECRET|PASSWORD|PRIVATE[_-]?KEY)[A-Z0-9_]*)\b\s*[:=]\s*[\"']([^\"']{8,})[\"']"
)
HEADING_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)

SECRET_VALUE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("OpenAI-style token", re.compile(r"sk-[A-Za-z0-9_-]{20,}")),
    ("Google API key", re.compile(r"AIza[0-9A-Za-z_-]{20,}")),
    ("AWS access key", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("Private key block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"gh[pousr]_[A-Za-z0-9_]{20,}")),
)

PROMPT_PATTERNS = (
    "system_prompt",
    "system prompt",
    "prompt_template",
    "chatprompttemplate",
    "prompttemplate",
    'role": "system"',
    "role': 'system'",
    "you are a",
    "instructions =",
)
RAG_PATTERNS = (
    "retriever",
    "vectorstore",
    "vector_store",
    "similarity_search",
    "as_retriever",
    "embedding",
    "embeddings",
    "faiss",
    "chroma",
    "pinecone",
    "qdrant",
    "weaviate",
    "milvus",
    "lancedb",
)
TOOL_PATTERNS = (
    "@tool",
    "bind_tools",
    "tool_calls",
    "function_call",
    "tools=",
    '"tools"',
    "AgentExecutor",
    "create_react_agent",
    "langgraph",
    "crewai",
    "autogen",
)


@dataclass(frozen=True)
class EvidenceHit:
    kind: str
    name: str
    path: str
    line: int | None = None
    detail: str = ""
    confidence: str = "medium"
    snippet: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "name": self.name,
            "path": self.path,
            "line": self.line,
            "detail": self.detail,
            "confidence": self.confidence,
            "snippet": self.snippet,
        }

    def ref(self) -> str:
        return f"{self.path}:{self.line}" if self.line else self.path


@dataclass(frozen=True)
class RepoEvidence:
    root: Path
    project_name: str
    description: str
    license_name: str
    repository_url: str
    readme_path: str | None = None
    pyproject_present: bool = False
    package_json_present: bool = False
    requirements_present: bool = False
    python_package: bool = False
    node_package: bool = False
    languages: tuple[str, ...] = ()
    frameworks: tuple[str, ...] = ()
    ai_providers: tuple[str, ...] = ()
    model_names: tuple[str, ...] = ()
    dependencies: tuple[str, ...] = ()
    env_vars: tuple[str, ...] = ()
    data_files: tuple[str, ...] = ()
    doc_files: tuple[str, ...] = ()
    test_paths: tuple[str, ...] = ()
    eval_paths: tuple[str, ...] = ()
    workflow_paths: tuple[str, ...] = ()
    docker_present: bool = False
    risk_signals: tuple[str, ...] = ()
    maintenance_signals: tuple[str, ...] = ()
    scanned_files: int = 0
    skipped_files: int = 0
    notes: tuple[str, ...] = field(default_factory=tuple)
    provider_hits: tuple[EvidenceHit, ...] = ()
    framework_hits: tuple[EvidenceHit, ...] = ()
    model_hits: tuple[EvidenceHit, ...] = ()
    env_var_hits: tuple[EvidenceHit, ...] = ()
    prompt_hits: tuple[EvidenceHit, ...] = ()
    rag_hits: tuple[EvidenceHit, ...] = ()
    tool_hits: tuple[EvidenceHit, ...] = ()
    route_hits: tuple[EvidenceHit, ...] = ()
    external_call_hits: tuple[EvidenceHit, ...] = ()
    secret_hits: tuple[EvidenceHit, ...] = ()
    data_schema_hits: tuple[EvidenceHit, ...] = ()
    config_files: tuple[str, ...] = ()
    lock_files: tuple[str, ...] = ()
    entrypoints: tuple[str, ...] = ()
    routes: tuple[str, ...] = ()
    confidence_score: int = 0
    readiness_score: int = 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "root": str(self.root),
            "project_name": self.project_name,
            "description": self.description,
            "license": self.license_name,
            "repository_url": self.repository_url,
            "readme_path": self.readme_path,
            "pyproject_present": self.pyproject_present,
            "package_json_present": self.package_json_present,
            "requirements_present": self.requirements_present,
            "python_package": self.python_package,
            "node_package": self.node_package,
            "languages": list(self.languages),
            "frameworks": list(self.frameworks),
            "ai_providers": list(self.ai_providers),
            "model_names": list(self.model_names),
            "dependencies": list(self.dependencies),
            "env_vars": list(self.env_vars),
            "data_files": list(self.data_files),
            "doc_files": list(self.doc_files),
            "test_paths": list(self.test_paths),
            "eval_paths": list(self.eval_paths),
            "workflow_paths": list(self.workflow_paths),
            "docker_present": self.docker_present,
            "risk_signals": list(self.risk_signals),
            "maintenance_signals": list(self.maintenance_signals),
            "scanned_files": self.scanned_files,
            "skipped_files": self.skipped_files,
            "notes": list(self.notes),
            "provider_hits": [hit.as_dict() for hit in self.provider_hits],
            "framework_hits": [hit.as_dict() for hit in self.framework_hits],
            "model_hits": [hit.as_dict() for hit in self.model_hits],
            "env_var_hits": [hit.as_dict() for hit in self.env_var_hits],
            "prompt_hits": [hit.as_dict() for hit in self.prompt_hits],
            "rag_hits": [hit.as_dict() for hit in self.rag_hits],
            "tool_hits": [hit.as_dict() for hit in self.tool_hits],
            "route_hits": [hit.as_dict() for hit in self.route_hits],
            "external_call_hits": [hit.as_dict() for hit in self.external_call_hits],
            "secret_hits": [hit.as_dict() for hit in self.secret_hits],
            "data_schema_hits": [hit.as_dict() for hit in self.data_schema_hits],
            "config_files": list(self.config_files),
            "lock_files": list(self.lock_files),
            "entrypoints": list(self.entrypoints),
            "routes": list(self.routes),
            "confidence_score": self.confidence_score,
            "readiness_score": self.readiness_score,
        }


def analyze_repository(
    root: Path | str = ".", *, max_files: int = 5000, max_bytes: int = 512_000
) -> RepoEvidence:
    root_path = Path(root).resolve()
    project_name = _name_from_path(root_path)
    description = "Repository purpose was inferred from metadata and static code evidence; verify before release."
    license_name = _infer_license(root_path)
    repository_url = _infer_repository_url(root_path)
    dependencies: set[str] = set()
    frameworks: set[str] = set()
    ai_providers: set[str] = set()
    model_names: set[str] = set()
    env_vars: set[str] = set()
    data_files: list[str] = []
    doc_files: list[str] = []
    test_paths: list[str] = []
    eval_paths: list[str] = []
    workflow_paths: list[str] = []
    config_files: list[str] = []
    lock_files: list[str] = []
    entrypoints: list[str] = []
    notes: list[str] = []
    language_counter: Counter[str] = Counter()
    provider_hits = _HitStore()
    framework_hits = _HitStore()
    model_hits = _HitStore()
    env_var_hits = _HitStore()
    prompt_hits = _HitStore()
    rag_hits = _HitStore()
    tool_hits = _HitStore()
    route_hits = _HitStore()
    external_call_hits = _HitStore()
    secret_hits = _HitStore()
    data_schema_hits = _HitStore()

    readme_path, readme_title, readme_summary = _readme_summary(root_path)
    if readme_title:
        project_name = readme_title
    if readme_summary:
        description = readme_summary

    pyproject_present = (root_path / "pyproject.toml").exists()
    package_json_present = (root_path / "package.json").exists()
    requirements_present = (root_path / "requirements.txt").exists()
    docker_present = any(
        (root_path / name).exists() for name in ("Dockerfile", "docker-compose.yml", "compose.yml")
    )

    pyproject_data = _read_pyproject(root_path / "pyproject.toml")
    if pyproject_data:
        project = (
            pyproject_data.get("project", {})
            if isinstance(pyproject_data.get("project"), dict)
            else {}
        )
        if isinstance(project.get("name"), str):
            project_name = str(project["name"])
        if isinstance(project.get("description"), str) and project.get("description"):
            description = str(project["description"])
        license_name = _license_from_project(project, license_name)
        urls = project.get("urls")
        if isinstance(urls, dict):
            for key in ("Repository", "Source", "Homepage", "Documentation"):
                value = urls.get(key)
                if isinstance(value, str) and value.startswith(("http://", "https://")):
                    repository_url = value
                    break
        deps = project.get("dependencies")
        if isinstance(deps, list):
            for dep in deps:
                _record_dependency(
                    str(dep), "pyproject.toml", dependencies, provider_hits, framework_hits
                )
        optional = project.get("optional-dependencies")
        if isinstance(optional, dict):
            for dep_list in optional.values():
                if isinstance(dep_list, list):
                    for dep in dep_list:
                        _record_dependency(
                            str(dep), "pyproject.toml", dependencies, provider_hits, framework_hits
                        )
        scripts = project.get("scripts")
        if isinstance(scripts, dict):
            for script_name, script_target in scripts.items():
                entrypoints.append(f"console script `{script_name}` -> `{script_target}`")

    package_data = _read_json(root_path / "package.json")
    if package_data:
        if not pyproject_data and isinstance(package_data.get("name"), str):
            project_name = str(package_data["name"])
        if isinstance(package_data.get("description"), str) and package_data.get("description"):
            description = str(package_data["description"])
        if isinstance(package_data.get("license"), str) and license_name == "Not declared":
            license_name = str(package_data["license"])
        repo = package_data.get("repository")
        if isinstance(repo, dict) and isinstance(repo.get("url"), str):
            repository_url = str(repo["url"]).replace("git+", "")
        elif isinstance(repo, str):
            repository_url = repo
        for section in (
            "dependencies",
            "devDependencies",
            "peerDependencies",
            "optionalDependencies",
        ):
            values = package_data.get(section)
            if isinstance(values, dict):
                for name in values:
                    _record_dependency(
                        str(name), "package.json", dependencies, provider_hits, framework_hits
                    )
        scripts = package_data.get("scripts")
        if isinstance(scripts, dict):
            for script_name, script_value in scripts.items():
                entrypoints.append(f"npm script `{script_name}` -> `{script_value}`")

    if requirements_present:
        for dep, line in _read_requirements_with_lines(root_path / "requirements.txt"):
            _record_dependency(
                dep, "requirements.txt", dependencies, provider_hits, framework_hits, line=line
            )

    scanned_files = 0
    skipped_files = 0
    for path in _iter_files(root_path):
        rel = _safe_rel(path, root_path)
        ext = path.suffix.lower()
        language = _language_for_ext(ext, path.name)
        if language:
            language_counter[language] += 1
        if path.name in CONFIG_NAMES or rel.startswith(".github/workflows/"):
            _append_limited(config_files, rel, 120)
        if path.name in LOCK_NAMES:
            _append_limited(lock_files, rel, 80)
        if path.name in {"Dockerfile", "docker-compose.yml", "compose.yml"}:
            docker_present = True
        if _looks_like_entrypoint(rel):
            _append_limited(entrypoints, rel, 120)
        if ext in DATA_EXTENSIONS or _is_under(
            rel, ("data", "dataset", "datasets", "samples", "fixtures")
        ):
            _append_limited(data_files, rel, 120)
            hit = _infer_data_schema(path, root_path)
            if hit:
                data_schema_hits.add(hit)
        if ext in DOC_EXTENSIONS:
            _append_limited(doc_files, rel, 120)
        if _looks_like_test(rel):
            _append_limited(test_paths, rel, 120)
        if _looks_like_eval(rel):
            _append_limited(eval_paths, rel, 120)
        if rel.startswith(".github/workflows/"):
            _append_limited(workflow_paths, rel, 120)
        if scanned_files >= max_files:
            skipped_files += 1
            continue
        if ext not in TEXT_EXTENSIONS and path.name not in {"Dockerfile", "Makefile"}:
            continue
        if _too_large(path, max_bytes):
            skipped_files += 1
            continue
        scanned_files += 1
        text = _read_text(path, max_bytes=max_bytes)
        if not text:
            continue
        if _is_cardforge_rule_file(rel, text):
            # Avoid classifying scanner rule tables, templates, and docs as actual AI use
            # when CardForge analyzes its own repository.
            continue
        scan = _scan_text_file(path, root_path, text)
        dependencies.update(scan["dependencies"])
        for hit in scan["provider_hits"]:
            provider_hits.add(hit)
            ai_providers.add(hit.name)
        for hit in scan["framework_hits"]:
            framework_hits.add(hit)
            frameworks.add(hit.name)
        for hit in scan["model_hits"]:
            model_hits.add(hit)
            model_names.add(hit.name)
        for hit in scan["env_var_hits"]:
            env_var_hits.add(hit)
            env_vars.add(hit.name)
        for store_name, store in (
            ("prompt_hits", prompt_hits),
            ("rag_hits", rag_hits),
            ("tool_hits", tool_hits),
            ("route_hits", route_hits),
            ("external_call_hits", external_call_hits),
            ("secret_hits", secret_hits),
        ):
            for hit in scan[store_name]:
                store.add(hit)

    _classify_dependency_markers(
        dependencies, frameworks, ai_providers, provider_hits, framework_hits
    )
    routes = tuple(_unique_preserve_order(hit.name for hit in route_hits.items()))[:80]
    risks = _risk_signals(
        ai_providers=ai_providers,
        frameworks=frameworks,
        env_vars=env_vars,
        data_files=data_files,
        eval_paths=eval_paths,
        test_paths=test_paths,
        docker_present=docker_present,
        secret_hits=secret_hits.items(),
        route_hits=route_hits.items(),
        tool_hits=tool_hits.items(),
        rag_hits=rag_hits.items(),
        workflow_paths=workflow_paths,
        license_name=license_name,
    )
    maintenance = _maintenance_signals(
        root_path, test_paths, workflow_paths, docker_present, lock_files
    )
    if not ai_providers:
        notes.append(
            "No AI provider or model framework was confidently detected from dependency declarations, imports, or source text."
        )
    if not eval_paths:
        notes.append("No dedicated evaluation directory or benchmark files were detected.")
    if secret_hits.items():
        notes.append(
            "Potential secret material was detected. CardForge redacts values; manually rotate and remove any real secrets before publishing."
        )

    provider_tuple = tuple(_dedupe_hits(provider_hits.items()))[:120]
    framework_tuple = tuple(_dedupe_hits(framework_hits.items()))[:120]
    confidence_score = _confidence_score(
        readme_path=readme_path,
        provider_hits=provider_tuple,
        model_hits=tuple(model_hits.items()),
        data_schema_hits=tuple(data_schema_hits.items()),
        route_hits=tuple(route_hits.items()),
        test_paths=test_paths,
        eval_paths=eval_paths,
    )
    readiness_score = _readiness_score(
        readme_path=readme_path,
        license_name=license_name,
        workflow_paths=workflow_paths,
        test_paths=test_paths,
        eval_paths=eval_paths,
        secret_hits=tuple(secret_hits.items()),
        lock_files=lock_files,
    )

    return RepoEvidence(
        root=root_path,
        project_name=_clean(project_name) or _name_from_path(root_path),
        description=_clean(description),
        license_name=_clean(license_name),
        repository_url=_clean(repository_url),
        readme_path=readme_path,
        pyproject_present=pyproject_present,
        package_json_present=package_json_present,
        requirements_present=requirements_present,
        python_package=pyproject_present
        or any(root_path.glob("*.py"))
        or (root_path / "src").exists(),
        node_package=package_json_present,
        languages=tuple(name for name, _ in language_counter.most_common(10)),
        frameworks=tuple(sorted(frameworks)),
        ai_providers=tuple(sorted(ai_providers)),
        model_names=tuple(sorted(model_names))[:40],
        dependencies=tuple(sorted(dep for dep in dependencies if dep))[:200],
        env_vars=tuple(sorted(env_vars))[:120],
        data_files=tuple(data_files),
        doc_files=tuple(doc_files),
        test_paths=tuple(test_paths),
        eval_paths=tuple(eval_paths),
        workflow_paths=tuple(workflow_paths),
        docker_present=docker_present,
        risk_signals=tuple(risks),
        maintenance_signals=tuple(maintenance),
        scanned_files=scanned_files,
        skipped_files=skipped_files,
        notes=tuple(notes),
        provider_hits=provider_tuple,
        framework_hits=framework_tuple,
        model_hits=tuple(_dedupe_hits(model_hits.items()))[:80],
        env_var_hits=tuple(_dedupe_hits(env_var_hits.items()))[:120],
        prompt_hits=tuple(_dedupe_hits(prompt_hits.items()))[:80],
        rag_hits=tuple(_dedupe_hits(rag_hits.items()))[:80],
        tool_hits=tuple(_dedupe_hits(tool_hits.items()))[:80],
        route_hits=tuple(_dedupe_hits(route_hits.items()))[:120],
        external_call_hits=tuple(_dedupe_hits(external_call_hits.items()))[:80],
        secret_hits=tuple(_dedupe_hits(secret_hits.items()))[:80],
        data_schema_hits=tuple(_dedupe_hits(data_schema_hits.items()))[:80],
        config_files=tuple(config_files),
        lock_files=tuple(lock_files),
        entrypoints=tuple(_unique_preserve_order(entrypoints))[:120],
        routes=routes,
        confidence_score=confidence_score,
        readiness_score=readiness_score,
    )


class _HitStore:
    def __init__(self) -> None:
        self._hits: list[EvidenceHit] = []
        self._keys: set[tuple[str, str, str, int | None, str]] = set()

    def add(self, hit: EvidenceHit) -> None:
        key = (hit.kind, hit.name, hit.path, hit.line, hit.detail)
        if key in self._keys:
            return
        self._keys.add(key)
        self._hits.append(hit)

    def items(self) -> list[EvidenceHit]:
        return list(self._hits)


def _append_limited(items: list[str], value: str, limit: int) -> None:
    if value not in items and len(items) < limit:
        items.append(value)


def _iter_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        try:
            rel_parts = path.relative_to(root).parts
        except ValueError:
            continue
        if any(part in SKIP_DIRS for part in rel_parts):
            continue
        if path.is_file():
            files.append(path)
    return sorted(files)


def _read_text(path: Path, *, max_bytes: int = 512_000) -> str:
    try:
        data = path.read_bytes()[:max_bytes]
        if b"\x00" in data:
            return ""
        return data.decode("utf-8", errors="ignore")
    except OSError:
        return ""


def _too_large(path: Path, max_bytes: int) -> bool:
    try:
        return path.stat().st_size > max_bytes
    except OSError:
        return True


def _read_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _read_pyproject(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return {}


def _read_requirements_with_lines(path: Path) -> list[tuple[str, int]]:
    deps: list[tuple[str, int]] = []
    if not path.exists():
        return deps
    for line_number, raw in enumerate(
        path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1
    ):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        deps.append((_normalize_dependency_name(line), line_number))
    return deps


def _record_dependency(
    raw: str,
    path: str,
    dependencies: set[str],
    provider_hits: _HitStore,
    framework_hits: _HitStore,
    *,
    line: int | None = None,
) -> None:
    dep = _normalize_dependency_name(raw)
    if not dep:
        return
    dependencies.add(dep)
    for label, markers in AI_DEPENDENCY_MARKERS.items():
        if _matches_any_marker(dep, markers):
            provider_hits.add(
                EvidenceHit(
                    kind="ai_provider",
                    name=label,
                    path=path,
                    line=line,
                    detail=f"Declared dependency `{dep}`",
                    confidence="high",
                )
            )
    for label, markers in FRAMEWORK_MARKERS.items():
        if _matches_any_marker(dep, markers):
            framework_hits.add(
                EvidenceHit(
                    kind="framework",
                    name=label,
                    path=path,
                    line=line,
                    detail=f"Declared dependency `{dep}`",
                    confidence="high",
                )
            )


def _normalize_dependency_name(raw: str) -> str:
    value = raw.strip().split(";")[0].strip()
    value = re.split(r"[<>=!~\[\s]", value, maxsplit=1)[0]
    return value.strip().lower().replace("_", "-")


def _matches_any_marker(value: str, markers: tuple[str, ...]) -> bool:
    normalized = value.lower().replace("_", "-")
    for marker in markers:
        mark = marker.lower().replace("_", "-")
        if (
            normalized == mark
            or normalized.startswith(mark + "-")
            or normalized.startswith(mark + ".")
        ):
            return True
        if mark.startswith("@") and normalized.startswith(mark):
            return True
    return False


def _scan_text_file(path: Path, root: Path, text: str) -> dict[str, Any]:
    rel = _safe_rel(path, root)
    dependencies: set[str] = set()
    provider_hits = _HitStore()
    framework_hits = _HitStore()
    model_hits = _HitStore()
    env_var_hits = _HitStore()
    prompt_hits = _HitStore()
    rag_hits = _HitStore()
    tool_hits = _HitStore()
    route_hits = _HitStore()
    external_call_hits = _HitStore()
    secret_hits = _HitStore()
    ext = path.suffix.lower()
    is_source = ext in SOURCE_EXTENSIONS or path.name in {"Dockerfile", "Makefile"}
    is_runtime_source = is_source and not _looks_like_test(rel)
    is_config = path.name in CONFIG_NAMES or ext in {
        ".toml",
        ".yaml",
        ".yml",
        ".json",
        ".env",
        ".sample",
        ".example",
    }
    is_prompt_asset = any(
        token in path.name.lower() for token in ("prompt", "system_message", "instructions")
    )

    if is_runtime_source and ext == ".py":
        for match in PY_IMPORT_RE.finditer(text):
            module = (match.group(1) or match.group(2) or "").strip()
            if module:
                dep = module.split(".")[0].replace("_", "-").lower()
                dependencies.add(dep)
                line_number = _line_for_offset(text, match.start())
                _classify_import(module, rel, line_number, provider_hits, framework_hits)
    if is_runtime_source and ext in {".js", ".jsx", ".ts", ".tsx"}:
        for match in JS_IMPORT_RE.finditer(text):
            module = match.group(1).strip()
            if module and not module.startswith((".", "/")):
                dep = (
                    module.split("/")[0].lower()
                    if not module.startswith("@")
                    else "/".join(module.split("/")[:2]).lower()
                )
                dependencies.add(dep)
                line_number = _line_for_offset(text, match.start())
                _classify_import(module, rel, line_number, provider_hits, framework_hits)

    if is_prompt_asset:
        prompt_hits.add(
            EvidenceHit(
                kind="prompt",
                name="Prompt asset",
                path=rel,
                detail="File name suggests prompt or instruction content",
                confidence="medium",
            )
        )

    lines = text.splitlines()
    for line_number, line in enumerate(lines, start=1):
        stripped = line.strip()
        lowered = stripped.lower()
        if not stripped:
            continue

        if is_runtime_source or is_config:
            for match in MODEL_NAME_RE.finditer(line):
                value = _clean_model_name(match.group(1))
                if value:
                    model_hits.add(
                        EvidenceHit(
                            kind="model",
                            name=value,
                            path=rel,
                            line=line_number,
                            detail="Model/deployment string assignment",
                            confidence="high",
                            snippet=_redact_line(stripped),
                        )
                    )
            for match in JSON_MODEL_RE.finditer(line):
                value = _clean_model_name(match.group(1))
                if value:
                    model_hits.add(
                        EvidenceHit(
                            kind="model",
                            name=value,
                            path=rel,
                            line=line_number,
                            detail="Model/deployment string in mapping or JSON-like object",
                            confidence="high",
                            snippet=_redact_line(stripped),
                        )
                    )
            yaml_match = YAML_MODEL_RE.match(line)
            if yaml_match:
                value = _clean_model_name(yaml_match.group(1))
                if value:
                    model_hits.add(
                        EvidenceHit(
                            kind="model",
                            name=value,
                            path=rel,
                            line=line_number,
                            detail="Model/deployment string in YAML-like config",
                            confidence="medium",
                            snippet=_redact_line(stripped),
                        )
                    )
            for env_name in _env_names_from_line(line):
                env_var_hits.add(
                    EvidenceHit(
                        kind="env_var",
                        name=env_name,
                        path=rel,
                        line=line_number,
                        detail="Environment variable reference",
                        confidence="high",
                        snippet=_redact_line(stripped),
                    )
                )
                _provider_from_env(env_name, rel, line_number, provider_hits)

        if path.name.startswith(".env"):
            dotenv_match = DOTENV_RE.match(line)
            if dotenv_match:
                env_name = dotenv_match.group(1)
                env_var_hits.add(
                    EvidenceHit(
                        kind="env_var",
                        name=env_name,
                        path=rel,
                        line=line_number,
                        detail="Environment variable declared in dotenv-style file",
                        confidence="high",
                        snippet=_redact_line(stripped),
                    )
                )
                _provider_from_env(env_name, rel, line_number, provider_hits)
                value = dotenv_match.group(2).strip().strip("\"'")
                if _looks_like_secret_value(value):
                    secret_hits.add(
                        EvidenceHit(
                            kind="secret",
                            name=env_name,
                            path=rel,
                            line=line_number,
                            detail="Dotenv value looks like a real secret, not only a variable name",
                            confidence="high",
                            snippet=_redact_line(stripped),
                        )
                    )

        for name, pattern in SECRET_VALUE_PATTERNS:
            if pattern.search(line):
                secret_hits.add(
                    EvidenceHit(
                        kind="secret",
                        name=name,
                        path=rel,
                        line=line_number,
                        detail="Secret-like literal detected and redacted",
                        confidence="high",
                        snippet=_redact_line(stripped),
                    )
                )
        for match in SECRET_ASSIGN_RE.finditer(line):
            key_name = match.group(1)
            value = match.group(2)
            if _looks_like_secret_value(value):
                secret_hits.add(
                    EvidenceHit(
                        kind="secret",
                        name=key_name,
                        path=rel,
                        line=line_number,
                        detail="Secret-like assignment detected and redacted",
                        confidence="high",
                        snippet=_redact_line(stripped),
                    )
                )

        if (is_runtime_source or is_prompt_asset) and any(
            pattern in lowered for pattern in PROMPT_PATTERNS
        ):
            prompt_hits.add(
                EvidenceHit(
                    kind="prompt",
                    name="Prompt/template logic",
                    path=rel,
                    line=line_number,
                    detail="Prompt-related symbol or instruction text",
                    confidence="medium",
                    snippet=_redact_line(stripped),
                )
            )
        if is_runtime_source and any(pattern in lowered for pattern in RAG_PATTERNS):
            rag_hits.add(
                EvidenceHit(
                    kind="rag",
                    name="Retrieval/vector signal",
                    path=rel,
                    line=line_number,
                    detail="Retrieval, embedding, or vector-store symbol",
                    confidence="medium",
                    snippet=_redact_line(stripped),
                )
            )
            provider_hits.add(
                EvidenceHit(
                    kind="ai_provider",
                    name="Vector search",
                    path=rel,
                    line=line_number,
                    detail="Retrieval/vector-store source signal",
                    confidence="medium",
                    snippet=_redact_line(stripped),
                )
            )
        if is_runtime_source and any(pattern.lower() in lowered for pattern in TOOL_PATTERNS):
            tool_hits.add(
                EvidenceHit(
                    kind="tool",
                    name="Agent/tool-calling signal",
                    path=rel,
                    line=line_number,
                    detail="Tool/function-calling or agent orchestration symbol",
                    confidence="medium",
                    snippet=_redact_line(stripped),
                )
            )

        route_match = (
            (PY_ROUTE_RE.search(line) or JS_ROUTE_RE.search(line)) if is_runtime_source else None
        )
        if route_match:
            method = route_match.group(1).upper()
            route = route_match.group(2)
            route_hits.add(
                EvidenceHit(
                    kind="route",
                    name=f"{method} {route}",
                    path=rel,
                    line=line_number,
                    detail="Application route detected",
                    confidence="high",
                    snippet=_redact_line(stripped),
                )
            )
        if is_runtime_source and "export async function get" in lowered:
            route_hits.add(
                EvidenceHit(
                    kind="route",
                    name="GET handler",
                    path=rel,
                    line=line_number,
                    detail="Next.js-style GET route handler",
                    confidence="medium",
                    snippet=_redact_line(stripped),
                )
            )
        if is_runtime_source and "export async function post" in lowered:
            route_hits.add(
                EvidenceHit(
                    kind="route",
                    name="POST handler",
                    path=rel,
                    line=line_number,
                    detail="Next.js-style POST route handler",
                    confidence="medium",
                    snippet=_redact_line(stripped),
                )
            )
        if is_runtime_source:
            for match in FETCH_RE.finditer(line):
                external_call_hits.add(
                    EvidenceHit(
                        kind="external_call",
                        name=match.group(1),
                        path=rel,
                        line=line_number,
                        detail="HTTP/API call surface detected",
                        confidence="medium",
                        snippet=_redact_line(stripped),
                    )
                )

    return {
        "dependencies": dependencies,
        "provider_hits": provider_hits.items(),
        "framework_hits": framework_hits.items(),
        "model_hits": model_hits.items(),
        "env_var_hits": env_var_hits.items(),
        "prompt_hits": prompt_hits.items(),
        "rag_hits": rag_hits.items(),
        "tool_hits": tool_hits.items(),
        "route_hits": route_hits.items(),
        "external_call_hits": external_call_hits.items(),
        "secret_hits": secret_hits.items(),
    }


def _is_cardforge_rule_file(rel: str, text: str) -> bool:
    self_describing_files = {"src/cardforge/drafting.py", "src/cardforge/constants.py"}
    return rel in self_describing_files or (
        rel.startswith("src/cardforge/")
        and (
            "AI_DEPENDENCY_MARKERS" in text
            or "PROVIDER_IMPORTS" in text
            or "PROMPT_PATTERNS" in text
            or "SECRET_VALUE_PATTERNS" in text
        )
    )


def _classify_import(
    module: str, rel: str, line: int, provider_hits: _HitStore, framework_hits: _HitStore
) -> None:
    normalized = module.lower().replace("_", "-")
    for label, markers in PROVIDER_IMPORTS.items():
        for marker in markers:
            mark = marker.lower().replace("_", "-")
            if (
                normalized == mark
                or normalized.startswith(mark + ".")
                or normalized.startswith(mark + "/")
            ):
                provider_hits.add(
                    EvidenceHit(
                        kind="ai_provider",
                        name=label,
                        path=rel,
                        line=line,
                        detail=f"Imported module `{module}`",
                        confidence="high",
                    )
                )
                break
    for label, markers in FRAMEWORK_IMPORTS.items():
        for marker in markers:
            mark = marker.lower().replace("_", "-")
            if (
                normalized == mark
                or normalized.startswith(mark + ".")
                or normalized.startswith(mark + "/")
            ):
                framework_hits.add(
                    EvidenceHit(
                        kind="framework",
                        name=label,
                        path=rel,
                        line=line,
                        detail=f"Imported module `{module}`",
                        confidence="high",
                    )
                )
                break


def _provider_from_env(env_name: str, rel: str, line_number: int, provider_hits: _HitStore) -> None:
    lower = env_name.lower()
    mapping = (
        ("OPENAI", "OpenAI"),
        ("AZURE_OPENAI", "Azure OpenAI / Azure AI"),
        ("AZURE_AI", "Azure OpenAI / Azure AI"),
        ("ANTHROPIC", "Anthropic"),
        ("GEMINI", "Google Gemini / Vertex AI"),
        ("GOOGLE_API", "Google Gemini / Vertex AI"),
        ("VERTEX", "Google Gemini / Vertex AI"),
        ("OLLAMA", "Ollama"),
        ("COHERE", "Cohere"),
        ("GROQ", "Groq"),
        ("MISTRAL", "Mistral"),
    )
    for token, provider in mapping:
        if token.lower() in lower:
            provider_hits.add(
                EvidenceHit(
                    kind="ai_provider",
                    name=provider,
                    path=rel,
                    line=line_number,
                    detail=f"Provider-specific environment variable `{env_name}`",
                    confidence="medium",
                )
            )


def _env_names_from_line(line: str) -> set[str]:
    names: set[str] = set(PY_ENV_RE.findall(line))
    for direct, bracket in JS_ENV_RE.findall(line):
        if direct or bracket:
            names.add(direct or bracket)
    names.update(DENO_ENV_RE.findall(line))
    names.update(VITE_ENV_RE.findall(line))
    return names


def _classify_dependency_markers(
    dependencies: set[str],
    frameworks: set[str],
    ai_providers: set[str],
    provider_hits: _HitStore,
    framework_hits: _HitStore,
) -> None:
    for dep in sorted(dependencies):
        for label, markers in AI_DEPENDENCY_MARKERS.items():
            if _matches_any_marker(dep, markers):
                ai_providers.add(label)
                provider_hits.add(
                    EvidenceHit(
                        kind="ai_provider",
                        name=label,
                        path="dependency metadata/imports",
                        detail=f"Dependency/import `{dep}`",
                        confidence="high",
                    )
                )
        for label, markers in FRAMEWORK_MARKERS.items():
            if _matches_any_marker(dep, markers):
                frameworks.add(label)
                framework_hits.add(
                    EvidenceHit(
                        kind="framework",
                        name=label,
                        path="dependency metadata/imports",
                        detail=f"Dependency/import `{dep}`",
                        confidence="high",
                    )
                )


def _infer_data_schema(path: Path, root: Path) -> EvidenceHit | None:
    rel = _safe_rel(path, root)
    ext = path.suffix.lower()
    try:
        if ext in {".csv", ".tsv"}:
            delimiter = "\t" if ext == ".tsv" else ","
            with path.open("r", encoding="utf-8", errors="ignore", newline="") as handle:
                reader = csv.reader(handle, delimiter=delimiter)
                header = next(reader, [])
            fields = [field.strip() for field in header if field.strip()][:30]
            if fields:
                return EvidenceHit(
                    kind="data_schema",
                    name=rel,
                    path=rel,
                    line=1,
                    detail="Detected tabular header fields: " + ", ".join(fields),
                    confidence="high",
                )
        if ext in {".jsonl", ".ndjson"}:
            for line_number, line in enumerate(
                path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1
            ):
                if not line.strip():
                    continue
                data = json.loads(line)
                if isinstance(data, dict):
                    fields = list(data.keys())[:30]
                    return EvidenceHit(
                        kind="data_schema",
                        name=rel,
                        path=rel,
                        line=line_number,
                        detail="Detected JSONL object fields: " + ", ".join(str(f) for f in fields),
                        confidence="medium",
                    )
                break
        if ext == ".json":
            data = json.loads(path.read_text(encoding="utf-8", errors="ignore")[:100_000])
            if isinstance(data, dict):
                fields = list(data.keys())[:30]
                return EvidenceHit(
                    kind="data_schema",
                    name=rel,
                    path=rel,
                    line=1,
                    detail="Detected JSON object fields: " + ", ".join(str(f) for f in fields),
                    confidence="medium",
                )
            if isinstance(data, list) and data and isinstance(data[0], dict):
                fields = list(data[0].keys())[:30]
                return EvidenceHit(
                    kind="data_schema",
                    name=rel,
                    path=rel,
                    line=1,
                    detail="Detected JSON array object fields: "
                    + ", ".join(str(f) for f in fields),
                    confidence="medium",
                )
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, csv.Error):
        return None
    return None


def _line_for_offset(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _clean_model_name(value: str) -> str:
    clean = value.strip().strip(" ,;)")
    if not clean or len(clean) > 120:
        return ""
    lower = clean.lower()
    if lower in {"model", "none", "unknown", "todo", "to complete", "your-model", "example"}:
        return ""
    if " " in clean:
        known_tokens = (
            "gpt",
            "llama",
            "claude",
            "gemini",
            "mistral",
            "bert",
            "t5",
            "mixtral",
            "phi",
            "qwen",
            "falcon",
            "deepseek",
            "embedding",
        )
        if not any(token in lower for token in known_tokens) or len(clean.split()) > 6:
            return ""
    return clean


def _redact_line(line: str) -> str:
    redacted = line
    for _, pattern in SECRET_VALUE_PATTERNS:
        redacted = pattern.sub("[REDACTED]", redacted)
    redacted = SECRET_ASSIGN_RE.sub(lambda m: f"{m.group(1)} = [REDACTED]", redacted)
    redacted = DOTENV_RE.sub(
        lambda m: (
            f"{m.group(1)}=[REDACTED]"
            if _looks_like_secret_value(m.group(2).strip().strip("\"'"))
            else m.group(0)
        ),
        redacted,
    )
    if len(redacted) > 180:
        redacted = redacted[:177] + "..."
    return redacted


def _looks_like_secret_value(value: str) -> bool:
    clean = value.strip().strip("\"'")
    if not clean:
        return False
    placeholder_tokens = {
        "changeme",
        "change_me",
        "example",
        "placeholder",
        "dummy",
        "test",
        "your-key",
        "your_api_key",
        "none",
        "null",
    }
    if clean.lower() in placeholder_tokens:
        return False
    if clean.startswith("${") or clean.startswith("$env:") or clean.startswith("%"):
        return False
    if any(pattern.search(clean) for _, pattern in SECRET_VALUE_PATTERNS):
        return True
    return len(clean) >= 20 and bool(re.fullmatch(r"[A-Za-z0-9_./+=:-]+", clean))


def _risk_signals(
    *,
    ai_providers: set[str],
    frameworks: set[str],
    env_vars: set[str],
    data_files: list[str],
    eval_paths: list[str],
    test_paths: list[str],
    docker_present: bool,
    secret_hits: list[EvidenceHit],
    route_hits: list[EvidenceHit],
    tool_hits: list[EvidenceHit],
    rag_hits: list[EvidenceHit],
    workflow_paths: list[str],
    license_name: str,
) -> list[str]:
    risks: list[str] = []
    cloud = {
        "OpenAI",
        "Azure OpenAI / Azure AI",
        "Anthropic",
        "Google Gemini / Vertex AI",
        "Cohere",
        "Groq",
        "Mistral",
    }
    if ai_providers & cloud:
        risks.append(
            "External AI provider signals detected; document data sharing, key management, cost, latency, outage behavior, and provider model-version drift."
        )
    if (
        rag_hits
        or "Vector search" in ai_providers
        or "LangChain" in ai_providers
        or "LlamaIndex" in ai_providers
    ):
        risks.append(
            "Retrieval/vector or orchestration signals detected; document prompt-injection defenses, source attribution, corpus freshness, and retrieval failure behavior."
        )
    if tool_hits:
        risks.append(
            "Agent/tool-calling signals detected; document allowed tools, side effects, permission boundaries, audit logs, and human approval requirements."
        )
    if route_hits:
        risks.append(
            "Application/API routes detected; document input schemas, authn/authz assumptions, rate limits, error handling, and abuse controls."
        )
    if data_files:
        risks.append(
            "Repository contains or references data files; document provenance, license, privacy, schema, and retention rules before publishing."
        )
    if not eval_paths:
        risks.append(
            "No dedicated eval or benchmark paths detected; add release-blocking AI behavior regression tests before claiming production readiness."
        )
    if not test_paths:
        risks.append(
            "No test paths detected; add unit/integration tests for non-AI logic and smoke tests for AI flows."
        )
    if secret_hits:
        risks.append(
            "Potential committed secret material detected; inspect, remove, rotate, and add prevention checks before open-sourcing."
        )
    if ai_providers and not env_vars:
        risks.append(
            "AI provider signals found but no environment variable names detected; document configuration and avoid hard-coded credentials."
        )
    if license_name == "Not declared":
        risks.append(
            "No repository license was detected; add a license before public open-source release."
        )
    if not workflow_paths:
        risks.append(
            "No GitHub workflow was detected; add CI to run tests and CardForge lint on pull requests."
        )
    if not docker_present:
        risks.append(
            "No Docker or compose file detected; document runtime setup clearly for reproducible deployment."
        )
    return risks


def _maintenance_signals(
    root: Path,
    test_paths: list[str],
    workflow_paths: list[str],
    docker_present: bool,
    lock_files: list[str],
) -> list[str]:
    signals: list[str] = []
    if test_paths:
        signals.append(f"Tests detected: {', '.join(test_paths[:8])}.")
    else:
        signals.append(
            "No tests were detected; add automated tests before relying on generated AI behavior."
        )
    if workflow_paths:
        signals.append(f"CI workflows detected: {', '.join(workflow_paths[:8])}.")
    else:
        signals.append("No CI workflow detected; add GitHub Actions or equivalent automation.")
    if lock_files:
        signals.append(f"Dependency lockfiles detected: {', '.join(lock_files[:8])}.")
    else:
        signals.append(
            "No dependency lockfile detected; pin or lock dependencies for reproducible releases."
        )
    if docker_present:
        signals.append("Container or compose configuration detected.")
    else:
        signals.append(
            "No Docker/compose file detected; document local and production runtime setup."
        )
    for name in ("SECURITY.md", "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "CHANGELOG.md"):
        if (root / name).exists():
            signals.append(f"Repository governance file detected: {name}.")
    return signals


def _confidence_score(
    *,
    readme_path: str | None,
    provider_hits: tuple[EvidenceHit, ...],
    model_hits: tuple[EvidenceHit, ...],
    data_schema_hits: tuple[EvidenceHit, ...],
    route_hits: tuple[EvidenceHit, ...],
    test_paths: list[str],
    eval_paths: list[str],
) -> int:
    score = 20
    if readme_path:
        score += 15
    if provider_hits:
        score += 20
    if model_hits:
        score += 15
    if data_schema_hits:
        score += 10
    if route_hits:
        score += 10
    if test_paths:
        score += 5
    if eval_paths:
        score += 5
    return min(score, 100)


def _readiness_score(
    *,
    readme_path: str | None,
    license_name: str,
    workflow_paths: list[str],
    test_paths: list[str],
    eval_paths: list[str],
    secret_hits: tuple[EvidenceHit, ...],
    lock_files: list[str],
) -> int:
    score = 0
    if readme_path:
        score += 15
    if license_name != "Not declared":
        score += 20
    if workflow_paths:
        score += 15
    if test_paths:
        score += 15
    if eval_paths:
        score += 20
    if lock_files:
        score += 10
    if not secret_hits:
        score += 5
    else:
        score -= 20
    return max(0, min(score, 100))


def _readme_summary(root: Path) -> tuple[str | None, str | None, str | None]:
    for name in ("README.md", "README.rst", "README.txt", "README"):
        path = root / name
        if not path.exists():
            continue
        text = _read_text(path, max_bytes=80_000)
        title_match = HEADING_RE.search(text)
        title = title_match.group(1).strip() if title_match else None
        summary = _first_paragraph(text)
        return name, title, summary
    return None, None, None


def _first_paragraph(text: str) -> str | None:
    lines: list[str] = []
    in_code = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if (
            in_code
            or not line
            or line.startswith("#")
            or line.startswith("!")
            or line.startswith("[")
        ):
            if lines:
                break
            continue
        if line.startswith(("- ", "* ", "|")):
            if lines:
                break
            continue
        lines.append(line)
        if len(" ".join(lines)) > 420:
            break
    summary = " ".join(lines).strip()
    return summary if summary else None


def _infer_license(root: Path) -> str:
    for name in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING", "NOTICE"):
        path = root / name
        if not path.exists():
            continue
        text = _read_text(path, max_bytes=20_000).lower()
        if "apache license" in text or "apache-2.0" in text:
            return "Apache-2.0"
        if "mit license" in text:
            return "MIT"
        if "bsd 3-clause" in text:
            return "BSD-3-Clause"
        if "gnu general public license" in text or "gpl" in text:
            return "GPL"
        return name
    return "Not declared"


def _license_from_project(project: dict[str, Any], fallback: str) -> str:
    value = project.get("license")
    if isinstance(value, str) and value:
        return value
    if isinstance(value, dict):
        for key in ("text", "file"):
            text = value.get(key)
            if isinstance(text, str) and text:
                return text
    return fallback


def _infer_repository_url(root: Path) -> str:
    git_config = root / ".git" / "config"
    if git_config.exists():
        text = _read_text(git_config, max_bytes=50_000)
        match = re.search(r"url\s*=\s*(.+)", text)
        if match:
            return match.group(1).strip()
    return "Not detected"


def _name_from_path(root: Path) -> str:
    return root.name.replace("_", "-") or "unnamed-project"


def _safe_rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _language_for_ext(ext: str, name: str = "") -> str | None:
    return {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript/React",
        ".ts": "TypeScript",
        ".tsx": "TypeScript/React",
        ".java": "Java",
        ".go": "Go",
        ".rs": "Rust",
        ".rb": "Ruby",
        ".php": "PHP",
        ".cs": "C#",
        ".kt": "Kotlin",
        ".swift": "Swift",
        ".md": "Markdown",
        ".mdx": "MDX",
        ".rst": "reStructuredText",
        ".json": "JSON",
        ".toml": "TOML",
        ".yaml": "YAML",
        ".yml": "YAML",
    }.get(ext) or ("Dockerfile" if name == "Dockerfile" else None)


def _is_under(rel: str, names: tuple[str, ...]) -> bool:
    parts = rel.split("/")
    return bool(parts and parts[0].lower() in names)


def _looks_like_test(rel: str) -> bool:
    lower = rel.lower()
    parts = lower.split("/")
    return (
        lower.startswith("tests/")
        or lower.startswith("test/")
        or lower.endswith("_test.py")
        or lower.endswith(".test.ts")
        or lower.endswith(".test.tsx")
        or lower.endswith(".spec.ts")
        or lower.endswith(".spec.tsx")
        or "tests" in parts
    )


def _looks_like_eval(rel: str) -> bool:
    lower = rel.lower()
    parts = lower.split("/")
    return any(
        part
        in {
            "eval",
            "evals",
            "evaluation",
            "evaluations",
            "benchmarks",
            "benchmark",
            "golden",
            "goldens",
        }
        for part in parts
    ) or lower.endswith(("eval.py", "evals.py", "benchmark.py"))


def _looks_like_entrypoint(rel: str) -> bool:
    lower = rel.lower()
    name = lower.rsplit("/", 1)[-1]
    return name in {
        "app.py",
        "main.py",
        "server.py",
        "manage.py",
        "streamlit_app.py",
        "index.js",
        "server.js",
        "app.js",
        "main.ts",
        "index.ts",
        "__main__.py",
    }


def _clean(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"\s+", " ", value).strip()


def _unique_preserve_order(values: Any) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        text = str(value)
        if text not in seen:
            seen.add(text)
            result.append(text)
    return result


def _dedupe_hits(hits: list[EvidenceHit]) -> list[EvidenceHit]:
    seen: set[tuple[str, str, str, int | None, str]] = set()
    result: list[EvidenceHit] = []
    for hit in hits:
        key = (hit.kind, hit.name, hit.path, hit.line, hit.detail)
        if key in seen:
            continue
        seen.add(key)
        result.append(hit)
    return sorted(result, key=lambda h: (h.path, h.line or 0, h.kind, h.name))
