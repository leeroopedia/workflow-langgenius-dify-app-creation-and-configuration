# Dify App Creation and Configuration

> Python client for automating the full lifecycle of LLM-powered applications on the [Dify](https://github.com/langgenius/dify) platform — from creation through testing to deployment.

## Overview

### What is this?

A Python workflow that programmatically creates, configures, tests, and publishes AI applications on a Dify instance. Instead of clicking through the Dify web UI, you define your app in a YAML config file (or in Python code) and run a single command to set everything up.

### Why use this?

Setting up Dify applications through the web interface is fine for one-off experiments, but becomes tedious when you need to:

- Reproduce the same app configuration across environments (dev, staging, production)
- Spin up multiple apps with similar configurations
- Version-control your app setup alongside your codebase
- Automate app provisioning in CI/CD pipelines

This workflow wraps the Dify Console API into a clean, typed Python interface with sensible defaults.

### When to use this?

- You have a running Dify instance and want to automate app management
- You need reproducible app configurations across environments
- You want to integrate Dify app provisioning into deployment scripts
- You prefer code-driven configuration over manual UI clicks

**Example use cases:**

- Bootstrap a customer support chatbot with predefined prompts and knowledge bases
- Create a batch of text-completion apps for different departments
- Set up a staging copy of a production app with one command
- Automate the full create-configure-test-publish cycle in CI

---

## Quick Start

### Prerequisites

- Python 3.10+
- A running Dify instance (self-hosted or cloud)
- A Dify Console API key

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-langgenius-dify-app-creation-and-configuration.git
cd workflow-langgenius-dify-app-creation-and-configuration
pip install -r requirements.txt
```

### Configuration

Copy the default config and set your credentials:

```bash
cp config/default.yaml config/local.yaml
```

Edit `config/local.yaml`:

```yaml
dify:
  base_url: "http://your-dify-instance/console/api"
  api_key: "your-console-api-key"

app:
  name: "My Chatbot"
  mode: "chat"
```

Or use environment variables:

```bash
export DIFY_BASE_URL="http://your-dify-instance/console/api"
export DIFY_API_KEY="your-console-api-key"
```

### Basic Usage

```bash
# Run the complete 6-step workflow
python scripts/run_workflow.py --config config/local.yaml

# Run only a specific step (e.g., create app)
python scripts/run_workflow.py --config config/local.yaml --step 1

# Configure an existing app (skip creation)
python scripts/run_workflow.py --config config/local.yaml --app-id abc-123 --step 2

# Dry run to validate config
python scripts/run_workflow.py --config config/local.yaml --dry-run
```

---

## Project Structure

```
workflow-langgenius-dify-app-creation-and-configuration/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml            # Default configuration with all options documented
├── src/
│   ├── __init__.py
│   ├── client/
│   │   ├── __init__.py
│   │   └── dify_client.py      # HTTP client with auth, JSON, and SSE support
│   ├── models/
│   │   ├── __init__.py
│   │   ├── app.py              # App, ModelConfig, CompletionParams, SiteConfig
│   │   ├── dataset.py          # DataSet, RetrievalConfig
│   │   └── prompt.py           # PromptTemplate, PromptVariable
│   ├── steps/
│   │   ├── __init__.py
│   │   ├── create_app.py       # Step 1: Create / copy / import application
│   │   ├── configure_model.py  # Step 2: Model provider and parameters
│   │   ├── design_prompt.py    # Step 3: Prompt template and variables
│   │   ├── connect_knowledge.py# Step 4: Knowledge base (dataset) attachment
│   │   ├── test_debug.py       # Step 5: Debug console testing with SSE
│   │   └── publish_deploy.py   # Step 6: Enable site/API and configure access
│   └── utils/
│       ├── __init__.py
│       └── config.py           # YAML config loading with env var overrides
├── scripts/
│   ├── run_workflow.py          # Main entry point — runs all 6 steps
│   ├── create_app.py           # Standalone app creation
│   └── test_app.py             # Standalone app testing
├── examples/
│   └── quickstart.py           # Programmatic usage example
└── tests/
    ├── __init__.py
    ├── test_models.py           # Model validation tests
    └── test_config.py           # Config loading tests
```

**Why this structure?**

This is an **API client / automation SDK** workflow. The structure separates concerns into:

- **`client/`** — Low-level HTTP transport (auth, serialization, SSE streaming)
- **`models/`** — Typed Pydantic models mirroring the Dify API data structures
- **`steps/`** — One module per workflow step, each wrapping specific API endpoints
- **`scripts/`** — CLI entry points for different usage patterns
- **`config/`** — YAML-driven configuration with environment variable overrides

This follows the pattern of Python SDK projects where the API surface is large and each operation maps to well-defined REST endpoints.

---

## Configuration

All settings live in `config/default.yaml`. Copy to `config/local.yaml` for your environment (local.yaml is gitignored).

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `dify.base_url` | Dify Console API root URL | `http://localhost/console/api` |
| `dify.api_key` | Console authentication token | (empty — required) |
| `app.name` | Application display name | `My Dify App` |
| `app.mode` | App mode: `chat`, `completion`, `agent-chat`, `advanced-chat`, `workflow` | `chat` |
| `model.provider` | LLM provider name | `openai` |
| `model.model_id` | Model identifier | `gpt-4o-mini` |
| `model.completion_params.temperature` | Randomness (0.0–2.0) | `0.7` |
| `model.completion_params.max_tokens` | Max response tokens | `512` |
| `prompt.template` | Prompt text with `{{variable}}` placeholders | (see default.yaml) |
| `knowledge.dataset_ids` | List of dataset IDs to attach | `[]` |
| `knowledge.retrieval.search_method` | `semantic_search`, `full_text_search`, `hybrid_search` | `hybrid_search` |
| `knowledge.retrieval.top_k` | Number of retrieved chunks | `4` |
| `publish.enable_site` | Enable public web interface | `true` |
| `publish.enable_api` | Enable REST API endpoint | `true` |

### Environment Variable Overrides

| Variable | Overrides |
|----------|-----------|
| `DIFY_BASE_URL` | `dify.base_url` |
| `DIFY_API_KEY` | `dify.api_key` |
| `DIFY_CONFIG` | Config file path |

---

## Detailed Usage

### Step-by-Step Guide

The workflow executes six steps in sequence:

**Step 1 — Create Application:** Initializes a new Dify app with the specified mode (chatbot, text completion, agent, or workflow). Alternatively, import from a DSL file or duplicate an existing app.

**Step 2 — Configure Model:** Selects the LLM provider and model, then sets generation parameters (temperature, max_tokens, top_p, penalties).

**Step 3 — Design Prompt:** Configures the prompt template with variable placeholders (`{{variable}}`), an opening statement, and suggested questions.

**Step 4 — Connect Knowledge Bases:** Attaches datasets for retrieval-augmented generation. Configures the search method, top-K, and score threshold.

**Step 5 — Test in Debug Console:** Sends a test message and streams the response via SSE. Logs token usage and latency.

**Step 6 — Publish and Deploy:** Enables the web interface and/or API endpoint for end-user access.

### Programmatic Usage

```python
from src.client import DifyClient
from src.models.app import AppMode, CompletionParams
from src.steps.create_app import create_app
from src.steps.configure_model import configure_model
from src.steps.publish_deploy import publish_app

client = DifyClient("http://localhost/console/api", api_key="sk-...")

app = create_app(client, name="My Bot", mode=AppMode.CHAT)
configure_model(client, app_id=app.id, provider="openai", model_id="gpt-4o")
publish_app(client, app_id=app.id, enable_site=True, enable_api=True)
```

### Individual Scripts

```bash
# Create a single app
python scripts/create_app.py --name "Support Bot" --mode chat

# Test an existing app
python scripts/test_app.py --app-id abc-123 --query "Hello!"

# Test in completion mode without streaming
python scripts/test_app.py --app-id abc-123 --query "Summarize this" --mode completion --no-stream
```

---

## Development

### Running Tests

```bash
pip install pytest
pytest tests/ -v
```

### Code Style

- Type hints on all function signatures
- Pydantic models for API data structures
- Docstrings following Google style (Args, Returns, Raises)
- Logging instead of print statements in library code

---

## References

- [Dify GitHub Repository](https://github.com/langgenius/dify) — Source platform
- [Dify Documentation](https://docs.dify.ai) — Official docs
- Source API implementations: `web/service/apps.ts`, `web/service/debug.ts`, `web/service/datasets.ts`

---

## License

MIT
