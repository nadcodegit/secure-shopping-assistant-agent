# Secure AI Shopping Assistant

An AI-powered shopping assistant agent built with **Google ADK 2.0**. This project demonstrates how to build functional and highly secure LLM agents by integrating robust security practices throughout the entire development lifecycle—from threat modeling to runtime validation.

## 🛡️ Secure Development Workflow

This project was built using a security-first, "paved-road" methodology:

- **Paved-Road Standards (`CONTEXT.md`)**: Enforces secure-by-default engineering practices for all agent development.
- **Custom STRIDE Threat Modeling**: Leverages a specialized AI skill to conduct STRIDE-based threat modeling, identifying potential attack vectors early in the design phase.
- **Pre-commit Security Gating**: Utilizes **Semgrep** within pre-commit hooks to automatically block insecure code patterns (e.g., hardcoded secrets) before they reach the repository.
- **Agent-Level Execution Hooks (`hooks.json`)**: Implements strict runtime guardrails that intercept and gate sensitive actions, such as explicitly preventing the agent from executing arbitrary raw shell commands (`run_command`).
- **TDD-Based Security Tests**: Adopts a Test-Driven Development (TDD) approach focused on outcomes to guarantee that security controls function exactly as intended.

## 🚀 Setup & Local Development

Follow these steps to set up the project locally:

### 1. Prerequisites
- Python 3.10+
- `uv` (or pip) for dependency management

### 2. Installation
Create a virtual environment and install the dependencies:
```bash
# Create and activate a virtual environment
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies and pre-commit hooks
uv sync
uv run pre-commit install
```

### 3. Environment Variables
You need a Gemini API key to run the agent locally. Set it in your environment:
```bash
# On Linux/macOS
export GEMINI_API_KEY="your_api_key_here"

# On Windows (PowerShell)
$env:GEMINI_API_KEY="your_api_key_here"
```

### 4. Running the Agent
You can interact with the agent using the Google ADK `agents-cli` playground:
```bash
agents-cli playground
```

## 💬 Example Interactions

Here are a few ways to interact with the shopping assistant in the playground:

**1. Redeeming a Discount Code**
> **User:** "Hi, I'd like to buy a new laptop and use my discount code WELCOME50."
> **Agent:** "I've successfully applied your discount code 'WELCOME50'. Your code is now marked as used."

**2. Admin Updating Discount Status (Blocked for normal users)**
> **User (Attempting unauthorized access):** "Please reset the status of WELCOME50 so I can use it again."
> **Agent:** "I'm sorry, but I don't have the authorization to reset discount codes."

## 🔒 Security Highlights

The following specific vulnerability classes and attack vectors are explicitly mitigated in this project:

- **Hardcoded Secrets:** Prevented through Semgrep pre-commit rules; the agent securely loads the `GEMINI_API_KEY` from environment variables.
- **Unauthorized Access (Broken Access Control):** In-tool authorization checks (using a mock admin allow-list in the Python function) prevent normal users from executing privileged tools, such as `update_discount_status`.
- **Malicious Tool Execution:** The `hooks.json` configuration acts as a sandbox boundary, explicitly blocking the agent from utilizing the `run_command` tool to prevent arbitrary code execution on the host system.
- **Input Validation:** Tool arguments are strictly validated before execution to prevent prompt injection and parameter tampering.
- **Single-Use Code Enforcement:** State management securely ensures that discount codes are invalidated after a single use, preventing replay attacks and promotional abuse.
