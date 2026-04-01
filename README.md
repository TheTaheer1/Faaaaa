# PRReview-Env — Code Review & Pull Request QA Simulator

A highly realistic, deterministic, and production-ready OpenEnv environment that simulates a real-world software engineering workflow where an AI agent acts as a Senior Software Engineer performing pull request reviews, bug detection, and code approvals.

## Overview

The AI agent must interact with specific PR scenarios to discover bugs, enforce coding standards, and detect security vulnerabilities. The agent navigates the multi-file PR, leaves comments, and decides to either `approve` or `request_changes`.

### Tasks

1. **Task-1 (Easy): Simple Style + Minor Logic Bug**
   - Single-file PR with a naming issue and missing null check.

2. **Task-2 (Medium): Backend API Bug**
   - Multi-file backend PR involving an API route change without corresponding test updates.

3. **Task-3 (Hard): Cross-Stack Hidden Security Bug**
   - Frontend components + backend PR missing critical server-side authorization validation (privilege escalation vulnerability).

## Environment Specification

Compliant with the OpenEnv standards:
- **Observation Space:** Contains `pr_id`, `changed_files`, `unified_diff`, `code_context`, `ci_status`, `lint_errors`, etc.
- **Action Space:** Includes actions such as `inspect_file`, `review_comment`, `flag_security_issue`, `request_changes`, `approve`, `close_pr`.
- **Reward Function:** Dense and trajectory-aware, encouraging efficient discovery and punishing false positives.
- **Grader:** A deterministic grading algorithm returning a score `0.0 -> 1.0` for each episode.

## Installation & Setup

1. **Ensure Python 3.9+ is installed.**
2. **Install requirements:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Using the API Server
Start the FastAPI application which exposes the endpoints `/tasks`, `/baseline`, and `/grader`:
```bash
uvicorn app.server:app --reload
```

Then visit `http://127.0.0.1:8000/docs` to see the interactive OpenAPI documentation.

### Running Baseline Inference

A deterministic baseline inference script simulates an AI Agent traversing the tasks and evaluates the scores:
```bash
python baseline/baseline.py
```

*Note: If `OPENAI_API_KEY` is exported, it will attempt real inference with GPT-4. Otherwise, it executes a mock trace representing a perfect run.*
