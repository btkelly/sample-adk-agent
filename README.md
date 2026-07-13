# Automotive Shopping & Build Management Agent (Sample ADK Project)

> [!IMPORTANT]
> **Educational Sample / Example Use Case Only**  
> This repository is a sample AI agent application created for learning and demonstration purposes. It showcases how to build, test, evaluate, and structure multi-agent systems using the [Google Agent Development Kit (ADK)](https://adk.dev/) and [`agents-cli`](https://adk.dev/agents-cli). **This application is for educational use and is not intended or hardened for direct production deployment.**

---

## 🚗 Overview

The **Automotive Shopping Agent** demonstrates a multi-agent architectural pattern in Google ADK for handling real-time web grounding alongside custom stateful function tools without triggering Automatic Function Calling (AFC) conflicts:

1. **`vehicle_research_agent` (Sub-Agent / Tool)**: A dedicated research specialist equipped with ADK's built-in `google_search` grounding tool. It performs live web queries to find up-to-date MSRPs, available trims, standard features, and package pricing for vehicles on sale today. To ensure strict model-internal grounding compatibility, transfer tools are disabled (`disallow_transfer_to_parent=True`, `disallow_transfer_to_peers=True`).
2. **`root_agent` (Coordinator Agent)**: The primary conversational entrypoint (`app/agent.py`). It invokes `vehicle_research_agent` via `AgentTool(vehicle_research_agent)` when the user asks to research or "build and price" a vehicle, and provides direct access to custom virtual garage tools (`save_vehicle_build`, `list_saved_builds`, `delete_saved_build`) that persist builds across turns in ADK's user-scoped session state (`tool_context.state["user:saved_builds"]`).

---

## 📚 Learning & Reference Documentation

To learn more about building agents with ADK and the command-line workflow toolkit, consult the official documentation:
- **[Google Agent Development Kit (ADK) Documentation](https://adk.dev/)** — Comprehensive guides on `Agent`, `ToolContext`, session services, and multi-agent workflows.
- **[agents-cli Documentation & Guide](https://adk.dev/agents-cli)** — Full command reference for scaffolding, evaluating, and deploying agents.
- **[Google Cloud Vertex AI & Gemini Models](https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/gemini)** — Overview of Gemini models and model-internal tools like `google_search`.

---

## 🏗️ Project Structure

```
automotive-shopping-agent/
├── app/                        # Core agent application
│   ├── __init__.py
│   ├── agent.py                # Defines vehicle_research_agent and root_agent
│   ├── tools.py                # Custom garage management tools (save, list, delete)
│   ├── fast_api_app.py         # FastAPI backend server with A2A and reasoning engine routes
│   └── app_utils/              # Shared telemetry, session services, and typing utilities
├── tests/
│   ├── eval/                   # End-to-end evaluation suite
│   │   ├── datasets/           # Multi-turn/single-turn evaluation datasets (basic-dataset.json)
│   │   ├── eval_config.yaml    # Evaluation configuration and metrics definitions
│   │   └── response_quality.py # Local deterministic LLM-as-judge scoring function
│   ├── integration/            # Integration tests (streaming, server E2E)
│   └── unit/                   # Unit tests (verifying custom tool execution and state changes)
├── .agents-cli-spec.md         # Architecture and design specification
├── GEMINI.md                   # AI-assisted development guidelines and phase commands
└── pyproject.toml              # Python dependencies and uv configuration
```

---

## 🚀 Quick Start & Local Testing

### 1. Prerequisites
Ensure you have [uv](https://docs.astral.sh/uv/getting-started/installation/) and [`agents-cli`](https://adk.dev/agents-cli) installed:
```bash
uv tool install google-agents-cli
```

### 2. Install Dependencies
Initialize and sync all project packages:
```bash
agents-cli install
```

### 3. Configure Local Environment
Copy `.env.example` to `.env` and provide your project or API preferences:
```bash
cp .env.example .env
```
*(By default, `.env.example` is configured for Vertex AI with Application Default Credentials or Google AI Studio keys).*

### 4. Run Interactive Playground
Test the agent locally inside a rich web-based chat interface:
```bash
agents-cli playground
```

---

## 🧪 Testing & Evaluation (`agents-cli eval`)

### Run Unit and Integration Tests
Execute standard Python code-level tests (verifying tool logic, state manipulation, and server routes):
```bash
uv run pytest tests/unit tests/integration
```

### Run Behavioral Evaluation Suite
Validate agent behavior, grounding accuracy, and tool orchestration across realistic user scenarios using LLM-as-judge grading:
```bash
agents-cli eval run
```

---

## 🛠️ Common Commands

| Command | Description |
|---|---|
| `agents-cli install` | Sync and install project dependencies using `uv` |
| `agents-cli playground` | Launch local web UI for interactive chat testing |
| `uv run pytest tests/unit tests/integration` | Run all unit and integration test suites |
| `agents-cli eval run` | Generate execution traces and grade behavioral quality against datasets |
| `agents-cli lint` | Run `ruff`, `ty`, and `codespell` code checks |
| `agents-cli deploy` | Package and deploy container to Google Cloud (`Agent Runtime` by default) |
